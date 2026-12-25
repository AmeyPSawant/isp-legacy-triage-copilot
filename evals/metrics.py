'''Metric helpers for retrieval and triage evaluation. Pure functions, easy to test.'''
import statistics


def _doc_ids(chunk_ids):
    return {c.split('#', 1)[0] for c in chunk_ids}


def recall_at_k(retrieved, gold_docs, k=4):
    '''Share of gold runbooks that appear in the top-k retrieved chunks.'''
    gold = set(gold_docs)
    if not gold:
        return 1.0
    return len(_doc_ids(retrieved[:k]) & gold) / len(gold)


def citation_precision(citations, gold_docs):
    '''Share of cited runbooks that are in the gold set. Empty citation list scores 1.0.'''
    cited = {c['doc_id'] if isinstance(c, dict) else c.doc_id for c in citations}
    if not cited:
        return 1.0
    return len(cited & set(gold_docs)) / len(cited)


def rate(flags):
    flags = list(flags)
    if not flags:
        return 0.0
    return sum(1 for f in flags if f) / len(flags)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else 0.0