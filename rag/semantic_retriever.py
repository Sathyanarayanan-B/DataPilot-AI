
from langchain_chroma import Chroma

from rag.embeddings import get_embedding_model

VECTOR_DB_PATH = "vector_db"
COLLECTION_NAME = "datapilot_knowledge"


class SemanticRetriever:

    def __init__(self):

        self.embeddings = get_embedding_model()

        self.vector_db = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=VECTOR_DB_PATH,
            embedding_function=self.embeddings
        )

    def search(self, question, top_k=3):

        results = self.vector_db.similarity_search_with_score(
            question,
            k=top_k
        )

        return results


if __name__ == "__main__":

    retriever = SemanticRetriever()

    question = input("Ask your database question: ")

    results = retriever.search(question, top_k=3)

    print("\n===== BGE SEMANTIC SEARCH =====")

    for index, (document, score) in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Distance:", round(score, 4))
        print("Source:", document.metadata.get("source"))
        print("Content:")
        print(document.page_content)
