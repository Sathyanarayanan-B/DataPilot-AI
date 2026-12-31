
import math
import re
from collections import Counter

from rag.knowledge_loader import (
    load_knowledge_documents,
    split_documents
)


def tokenize(text):
    return re.findall(r"\b[a-z0-9_]+\b", text.lower())


class BM25Retriever:

    def __init__(self, documents, k1=1.5, b=0.75):

        self.documents = documents
        self.k1 = k1
        self.b = b

        self.tokenized_docs = [
            tokenize(doc.page_content)
            for doc in documents
        ]

        self.doc_lengths = [
            len(tokens)
            for tokens in self.tokenized_docs
        ]

        self.total_docs = len(documents)

        self.avg_length = (
            sum(self.doc_lengths) / self.total_docs
            if self.total_docs else 0
        )

        self.document_frequency = Counter()

        for tokens in self.tokenized_docs:
            self.document_frequency.update(set(tokens))

    def search(self, query, top_k=3):

        query_terms = tokenize(query)

        # Add useful business synonyms
        synonyms = {
            "calculate": ["definition", "formula", "sum"],
            "revenue": ["sales_amount", "sales", "total"],
            "selling": ["price"],
            "customer": ["customers", "customer_key"],
            "product": ["products", "product_key"]
        }

        expanded_terms = list(query_terms)

        for term in query_terms:
            expanded_terms.extend(synonyms.get(term, []))

        query_terms = list(set(expanded_terms))

        scores = []

        for index, tokens in enumerate(self.tokenized_docs):

            term_counts = Counter(tokens)
            score = 0

            for term in query_terms:

                frequency = self.document_frequency.get(term, 0)

                if frequency == 0:
                    continue

                idf = math.log(
                    1 + (
                        self.total_docs - frequency + 0.5
                    ) / (frequency + 0.5)
                )

                tf = term_counts[term]
                length = self.doc_lengths[index]

                denominator = tf + self.k1 * (
                    1 - self.b + self.b * (
                        length / self.avg_length
                    )
                )

                score += idf * (
                    tf * (self.k1 + 1) / denominator
                )

            scores.append((score, index))

        ranked = sorted(
            scores,
            key=lambda item: item[0],
            reverse=True
        )

        return [
            (self.documents[index], score)
            for score, index in ranked[:top_k]
            if score > 0
        ]


if __name__ == "__main__":

    documents = load_knowledge_documents()
    chunks = split_documents(documents)

    retriever = BM25Retriever(chunks)

    question = input("Enter your question: ")

    results = retriever.search(question, top_k=3)

    print("\n===== BM25 SEARCH RESULTS =====")

    if not results:
        print("No matching documentation found.")

    for document, score in results:

        print("\nRelevance score:", round(score, 3))
        print("Source:", document.metadata["source"])
        print(document.page_content)
