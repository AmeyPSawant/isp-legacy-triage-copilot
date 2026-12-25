'''Record live model answers into cassettes. Safe to re-run: recorded tickets are skipped.'''
import argparse, asyncio, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from triage_copilot.cassettes import CassetteMiss
from triage_copilot.config import Settings
from triage_copilot.service import build_service
from evals.dataset import load_eval_set


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='record only the first N missing tickets')
    ap.add_argument('--offset', type=int, default=0)
    ap.add_argument('--sleep', type=float, default=6.5, help='seconds between live calls (free tier is about 10 requests per minute)')
    a = ap.parse_args()
    s = Settings()
    service = build_service(s)
    cases = load_eval_set()[a.offset:]
    if a.limit:
        cases = cases[:a.limit]
    recorded = skipped = 0
    for i, (ticket, _) in enumerate(cases, 1):
        try:
            await service.run(ticket, mode='replay')
            skipped += 1
            continue
        except CassetteMiss:
            pass
        for attempt in (1, 2):
            try:
                await service.run(ticket, mode='record')
                recorded += 1
                print(f'[{i}/{len(cases)}] recorded {ticket.ticket_id}', flush=True)
                break
            except Exception as e:
                print(f'[{i}/{len(cases)}] {ticket.ticket_id} attempt {attempt} failed: {e}', flush=True)
                if attempt == 2:
                    print('Stopping. Fix the error or wait for the rate limit to reset, then re-run the same command.', flush=True)
                    sys.exit(1)
                await asyncio.sleep(30)
        await asyncio.sleep(a.sleep)
    print(f'done: recorded {recorded}, already present {skipped}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())