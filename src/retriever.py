from src.vector_store import load_index

# Lower score = closer match. This is a starting value that we will tune.
THRESHOLD = 1.3


def retrieve(query, store=None, k=3, threshold=THRESHOLD):
    """Return (document, score) pairs that are close enough to the query."""
    store = store or load_index()
    results = store.similarity_search_with_score(query, k=k)
    return [(doc, score) for doc, score in results if score <= threshold]


if __name__ == "__main__":
    store = load_index()
    queries = [
        "database connection timeout on product page",
        "server ran out of RAM and the process was killed",
        "users cannot pay, gateway takes too long",
        "CSS button is not centered on mobile",
        "how to bake a chocolate cake",
    ]
    for query in queries:
        print(f"\n{query}")
        for doc, score in store.similarity_search_with_score(query, k=3):
            label = "USE " if score <= THRESHOLD else "skip"
            print(f"  {label}  {score:.3f}  {doc.metadata['source']}")