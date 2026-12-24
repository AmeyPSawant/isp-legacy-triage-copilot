import numpy as np

class FastEmbedEmbedder:
    def __init__(self, model_name: str):
        from fastembed import TextEmbedding
        self._m = TextEmbedding(model_name)
    @staticmethod
    def _norm(a):
        return a / np.linalg.norm(a, axis=1, keepdims=True)
    def embed_documents(self, texts):
        return self._norm(np.array(list(self._m.embed(texts))))
    def embed_query(self, text):
        return self._norm(np.array(list(self._m.embed([text]))))[0]

def build_embedder(s):
    if s.embed_provider == 'bedrock':
        from .bedrock import TitanEmbedder
        return TitanEmbedder(region=s.bedrock_region)
    return FastEmbedEmbedder(s.embed_model)