class Retriever:
    def __init__(self, store, embedder):
        self.store, self.embedder = store, embedder
    def search(self, text: str, k: int = 4):
        return self.store.search(text, self.embedder.embed_query(text), k)