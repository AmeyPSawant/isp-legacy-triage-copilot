'''Load the evaluation set: generated tickets plus hand-written hard cases.'''
import csv, json, pathlib
from triage_copilot.domain.models import Ticket

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVAL = ROOT / 'data' / 'eval'


def _to_ticket(row):
    data = dict(row)
    for k in ('state', 'tract_geoid', 'attachment_csv'):
        if not data.get(k) or data.get(k) == 'None':
            data[k] = None
    return Ticket(**data)


def load_eval_set():
    '''Return a list of (Ticket, gold dict).'''
    tickets = {}
    with open(ROOT / 'data' / 'synthetic' / 'tickets.csv', newline='') as f:
        for row in csv.DictReader(f):
            tickets[row['ticket_id']] = row
    out = []
    for line in (EVAL / 'gold.jsonl').read_text().splitlines():
        if not line.strip():
            continue
        g = json.loads(line)
        out.append((_to_ticket(tickets[g['ticket_id']]), g))
    hw = EVAL / 'hand_written.jsonl'
    if hw.exists():
        for line in hw.read_text().splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            g = dict(item['gold'])
            g.setdefault('source', 'hand_written')
            out.append((_to_ticket(item['ticket']), g))
    return out