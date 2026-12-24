from dataclasses import dataclass
from typing import Protocol
import numpy as np

@dataclass
class Hit:
    chunk_id: str
    doc_id: str
    title: str
    text: str
    score: float

class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> np.ndarray: ...
    def embed_query(self, text: str) -> np.ndarray: ...

class VectorStore(Protocol):
    def search(self, query: str, query_vec: np.ndarray, k: int) -> list[Hit]: ...

class GeoRepo(Protocol):
    def tiers(self, tract_geoid: str) -> dict | None: ...
    def providers(self, tract_geoid: str) -> list[dict]: ...
    def area_context(self, tract_geoid: str) -> dict | None: ...

class Outbox(Protocol):
    def put(self, ticket_id: str, payload: dict) -> bool: ...   # idempotent; False if it already existed