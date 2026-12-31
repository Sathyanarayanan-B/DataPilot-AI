
from rag.knowledge_loader import (
    load_knowledge_documents,
    split_documents
)

from rag.keyword_retriever import BM25Retriever
from rag.semantic_retriever import SemanticRetriever
from rag.reranker import reciprocal_rank_fusion
from rag.cross_encoder import rerank_documents


class HybridRetriever:

    def __init__(self):

        documents = load_knowledge_documents()
        self.chunks = split_documents(documents)

        self.bm25 = BM25Retriever(self.chunks)
        self.semantic = SemanticRetriever()

    def retrieve(self, question, top_k=3):

        print("\nRunning BM25 keyword search...")
        keyword_results = self.bm25.search(
            question, top_k=5
        )

        print("Running BGE semantic search...")
        semantic_results = self.semantic.search(
            question, top_k=5
        )

        print("Combining results using RRF...")

        fused_results = reciprocal_rank_fusion(
            [keyword_results, semantic_results],
            top_k=5
        )

        print("Reranking using Cross-Encoder...")

        reranked_results = rerank_documents(
            question,
            fused_results,
            top_k=top_k
        )

        return reranked_results


if __name__ == "__main__":

    retriever = HybridRetriever()

    question = input("Ask your database question: ")

    results = retriever.retrieve(question, top_k=3)

    print("\n===== DATAPILOT HYBRID RETRIEVAL =====")
    print("Question:", question)
    print("Retrieved chunks:", len(results))

    for index, (document, score) in enumerate(
        results, start=1
    ):

        print(f"\nResult {index}")
        print("Cross-Encoder Score:", round(score, 5))
        print("Source:", document.metadata.get("source"))
        print(document.page_content)
