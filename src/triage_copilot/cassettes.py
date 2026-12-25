import hashlib, json, pathlib

class CassetteMiss(KeyError):
    pass

def cassette_key(ticket_id, prompt_text, prompt_version, model_id):
    return hashlib.sha256(json.dumps([ticket_id, prompt_text, prompt_version, model_id]).encode()).hexdigest()[:16]

class Cassettes:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.rows = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                r = json.loads(line)
                self.rows[r['key']] = r
    def get(self, key):
        if key not in self.rows:
            raise CassetteMiss(key)
        return self.rows[key]
    def put(self, key, rec):
        rec['key'] = key
        self.rows[key] = rec
        with self.path.open('a') as f:
            f.write(json.dumps(rec) + '\n')