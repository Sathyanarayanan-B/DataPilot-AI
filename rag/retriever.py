
from pathlib import Path
import chromadb

from langchain_chroma import Chroma

from rag.embeddings import get_embedding_model
from rag.knowledge_loader import (
    load_knowledge_documents,
    split_documents
)

VECTOR_DB_PATH = Path("vector_db")
COLLECTION_NAME = "datapilot_knowledge"


def create_vector_database():

    print("Loading documentation...")

    documents = load_knowledge_documents()
    chunks = split_documents(documents)

    print("Total chunks:", len(chunks))

    print("\nLoading BGE Base model...")
    embeddings = get_embedding_model()

    # Connect to persistent ChromaDB
    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_PATH)
    )

    # Delete old collection before rebuilding
    existing = [
        collection.name
        for collection in client.list_collections()
    ]

    if COLLECTION_NAME in existing:
        client.delete_collection(COLLECTION_NAME)

    print("\nCreating vector database...")

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(VECTOR_DB_PATH)
    )

    print("\nVector database created successfully!")
    print("Stored chunks:", vector_db._collection.count())

    return vector_db


if __name__ == "__main__":

    create_vector_database()
