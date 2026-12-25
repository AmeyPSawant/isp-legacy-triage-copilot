import json, pathlib, sqlite3, time
from .config import Settings
from .adapters.llm import build_model
from .agents.triage_agent import Deps, build_agent
from .cassettes import Cassettes, cassette_key
from .domain.models import Ticket, TriageDecision
from .domain.policy import route
from .tools.core import build_tools

def build_user_prompt(t: Ticket, ctx: dict) -> str:
    chunks = '\n\n'.join('[' + h['chunk_id'] + '] ' + h['text'] for h in ctx['hits'])
    extra = json.dumps({k: v for k, v in ctx.items() if k != 'hits'}, default=str)[:1500]
    return '\n'.join(['<ticket>', 'requester: ' + t.requester_type, 'subject: ' + t.subject, 'body: ' + t.body[:1500], '</ticket>',
                      '<runbooks>', chunks, '</runbooks>', '', extra, ''])

class Traces:
    def __init__(self, path):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute('''CREATE TABLE IF NOT EXISTS traces(ts TEXT DEFAULT CURRENT_TIMESTAMP, ticket_id TEXT, source TEXT,
            model TEXT, latency_ms REAL, input_tokens INT, output_tokens INT, retries INT, category TEXT, severity TEXT,
            route TEXT, confidence REAL, citations INT, top1_score REAL)''')
    def add(self, **kw):
        cols = ','.join(kw)
        self.db.execute(f'INSERT INTO traces({cols}) VALUES ({",".join("?" * len(kw))})', tuple(kw.values()))
        self.db.commit()

class TriageService:
    def __init__(self, s: Settings, tools, agent, cassettes, traces, model_id: str):
        self.s, self.tools, self.agent, self.cassettes, self.traces, self.model_id = s, tools, agent, cassettes, traces, model_id

    async def run(self, ticket: Ticket, mode: str = 'live') -> dict:
        t0 = time.perf_counter()
        hits = self.tools.search_runbooks(ticket.subject + ' ' + ticket.body[:600], 4)
        ctx = {'hits': hits}
        if ticket.tract_geoid:
            ctx['area'] = self.tools.get_area_context(ticket.tract_geoid)
            ctx['serviceability'] = self.tools.lookup_serviceability(ticket.tract_geoid)
        if ticket.attachment_csv:
            ctx['csv_validation'] = self.tools.validate_subscriber_csv(ticket.attachment_csv)
        prompt = build_user_prompt(ticket, ctx)
        key = cassette_key(ticket.ticket_id, prompt, self.s.prompt_version, self.model_id)
        if mode == 'replay':
            rec = self.cassettes.get(key)
            decision, source = TriageDecision(**rec['decision']), 'replay'
            tokens, retries, latency = (rec['input_tokens'], rec['output_tokens']), rec['retries'], rec['latency_ms']
        else:
            result = await self.agent.run(prompt, deps=Deps(allowed_chunks={h['chunk_id'] for h in hits}, tools=self.tools))
            decision, source = result.output, 'live'
            u = result.usage() if callable(result.usage) else result.usage
            tokens = (getattr(u, 'input_tokens', None) or getattr(u, 'request_tokens', 0),
                      getattr(u, 'output_tokens', None) or getattr(u, 'response_tokens', 0))
            retries = max(0, sum(1 for m in result.all_messages() if getattr(m, 'kind', '') == 'request') - 1)
            latency = (time.perf_counter() - t0) * 1000
            if mode == 'record':
                self.cassettes.put(key, {'ticket_id': ticket.ticket_id, 'decision': decision.model_dump(mode='json'),
                                         'input_tokens': tokens[0], 'output_tokens': tokens[1], 'retries': retries, 'latency_ms': latency})
        packet = route(ticket, decision)
        self.traces.add(ticket_id=ticket.ticket_id, source=source, model=self.model_id, latency_ms=latency, input_tokens=tokens[0],
                        output_tokens=tokens[1], retries=retries, category=decision.category.value, severity=decision.severity.value,
                        route=packet.route, confidence=decision.confidence, citations=len(decision.citations),
                        top1_score=hits[0]['score'] if hits else 0.0)
        return {'packet': packet.model_dump(mode='json'), 'source': source, 'latency_ms': round(latency, 1),
                'retrieved': [h['chunk_id'] for h in hits]}

def build_service(s: Settings | None = None) -> TriageService:
    s = s or Settings()
    prompt = pathlib.Path(f'prompts/{s.prompt_version}.md').read_text()
    agent = build_agent(build_model(s), prompt, agentic=(s.triage_mode == 'agentic'))
    model_id = {'groq': s.groq_model, 'fallback': s.groq_model, 'cloudflare': s.cf_model, 'bedrock': s.bedrock_model}[s.llm_provider]
    return TriageService(s, build_tools(s), agent, Cassettes(f'data/cassettes/{s.prompt_version}.jsonl'), Traces(s.traces_path), model_id)