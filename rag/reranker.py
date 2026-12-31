
def reciprocal_rank_fusion(
    result_lists,
    k=60,
    top_k=5
):
    scores = {}
    documents = {}

    for results in result_lists:

        for rank, (document, _) in enumerate(results, start=1):

            key = (
                document.metadata.get("source", ""),
                document.page_content
            )

            scores[key] = scores.get(key, 0) + (
                1 / (k + rank)
            )

            documents[key] = document

    ranked_keys = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return [
        (documents[key], scores[key])
        for key in ranked_keys[:top_k]
    ]


if __name__ == "__main__":

    from rag.knowledge_loader import (
        load_knowledge_documents,
        split_documents
    )

    from rag.keyword_retriever import BM25Retriever

    documents = split_documents(
        load_knowledge_documents()
    )

    bm25 = BM25Retriever(documents)

    question = input("Enter your question: ")

    bm25_results = bm25.search(question, top_k=5)

    fused_results = reciprocal_rank_fusion(
        [bm25_results],
        top_k=3
    )

    print("\n===== RRF RESULTS =====")

    for document, score in fused_results:

        print("\nRRF Score:", round(score, 5))
        print(document.page_content)
