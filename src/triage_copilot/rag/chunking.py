import pathlib, re
import yaml

def load_runbooks(folder='data/runbooks'):
    for p in sorted(pathlib.Path(folder).glob('RB-*.md')):
        _, fm, body = p.read_text().split('---', 2)
        yield yaml.safe_load(fm), body.strip()

def chunk(meta, body):
    # One chunk per '##' section. Do not merge sections, or a short runbook
    # becomes one big chunk and the citation no longer points at a section.
    parts = ['## ' + s.strip() for s in re.split(r'(?m)^## ', body) if s.strip()]
    return [(meta['id'] + '#' + str(i), meta['title'] + '\n' + t) for i, t in enumerate(parts)]