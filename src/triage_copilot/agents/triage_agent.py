from dataclasses import dataclass, field
from pydantic_ai import Agent, ModelRetry, RunContext
from ..domain.models import Category, TriageDecision

@dataclass
class Deps:
    allowed_chunks: set = field(default_factory=set)
    tools: object = None

def build_agent(model, prompt: str, agentic: bool = False) -> Agent:
    agent = Agent(model, deps_type=Deps, output_type=TriageDecision, instructions=prompt, retries=2)

    @agent.output_validator
    def citations_are_real(ctx: RunContext[Deps], out: TriageDecision) -> TriageDecision:
        bad = [c.chunk_id for c in out.citations if c.chunk_id not in ctx.deps.allowed_chunks]
        if bad:
            raise ModelRetry('Cited chunk_ids that were not provided: ' + ', '.join(bad) + '. Cite only provided chunk_ids.')
        if out.category != Category.OUT_OF_SCOPE and not out.citations and not out.needs_more_info:
            raise ModelRetry('Give at least one citation, or list what is missing in needs_more_info.')
        return out

    if agentic:   # tools exposed to the model: real function calling, at the cost of extra LLM round trips
        @agent.tool
        def search_runbooks(ctx: RunContext[Deps], query: str, k: int = 4) -> list[dict]:
            res = ctx.deps.tools.search_runbooks(query, k)
            ctx.deps.allowed_chunks |= {r['chunk_id'] for r in res}
            return res

        @agent.tool
        def lookup_serviceability(ctx: RunContext[Deps], tract_geoid: str) -> dict:
            return ctx.deps.tools.lookup_serviceability(tract_geoid)

        @agent.tool
        def get_area_context(ctx: RunContext[Deps], tract_geoid: str) -> dict | None:
            return ctx.deps.tools.get_area_context(tract_geoid)
    return agent