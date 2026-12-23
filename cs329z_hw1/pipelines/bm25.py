import collections
import math

from cs329z_hw1.tokenizer import tokenize


def build_index(docs: list[str]) -> dict:
    postings = {}
    doc_len = []

    for doc_id, doc in enumerate(docs):
        # Count how many times each word appears in this document
        word_counts = collections.Counter(tokenize(doc))

        # Store document length, including empty documents
        doc_len.append(sum(word_counts.values()))

        # Add each word and its frequency to the inverted index
        for term, tf in word_counts.items():
            if term not in postings:
                postings[term] = {}

            postings[term][doc_id] = tf

    # Calculate collection statistics
    n = len(docs)
    avgdl = sum(doc_len) / n if n > 0 else 0.0

    return {
        "postings": postings,
        "doc_len": doc_len,
        "n": n,
        "avgdl": avgdl,
    }
def search_index(index: dict, query: str, k: int) -> list[tuple[int, float]]:
    # 1. Tokenize query and remove duplicates
    tokens = set(tokenize(query))

    # 2. Store scores for matching documents
    scores = {}

    # 3. BM25 parameters
    N = index["n"]
    avgdl = index["avgdl"]
    k1 = 1.5
    b = 0.75

    # 4. Search only query terms in the inverted index
    for term in tokens:
        postings = index["postings"].get(term)

        # Skip terms that don't exist in the index
        if not postings:
            continue

        # Number of documents containing this term
        n_t = len(postings)

        # Calculate IDF
        idf = math.log(
            (N - n_t + 0.5) / (n_t + 0.5) + 1
        )

        # 5. Calculate score for each matching document
        for doc_id, tf in postings.items():
            dl = index["doc_len"][doc_id]

            term_score = (
                idf * tf * (k1 + 1)
                / (tf + k1 * (1 - b + b * dl / avgdl))
            )

            # Add this term's score to document's total score
            scores[doc_id] = scores.get(doc_id, 0.0) + term_score

    # 6. Sort by score (descending), then doc_id (ascending)
    results = sorted(
        scores.items(),
        key=lambda pair: (-pair[1], pair[0])
    )[:k]

    # 7. Return (doc_id, score) pairs
    return [
        (int(doc_id), float(score))
        for doc_id, score in results
    ]