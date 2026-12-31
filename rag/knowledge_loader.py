
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


KNOWLEDGE_FOLDER = Path("knowledge/database_documentation")


def load_knowledge_documents():

    documents = []

    for file_path in KNOWLEDGE_FOLDER.glob("*.md"):

        content = file_path.read_text(encoding="utf-8")

        document = Document(
            page_content=content,
            metadata={
                "source": file_path.name,
                "file_path": str(file_path)
            }
        )

        documents.append(document)

    return documents


def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n## ", "\n### ", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


if __name__ == "__main__":

    documents = load_knowledge_documents()

    chunks = split_documents(documents)

    print("===== DOCUMENT CHUNKING =====")

    print("Documents loaded:", len(documents))
    print("Total chunks created:", len(chunks))

    for index, chunk in enumerate(chunks, start=1):

        print(f"\n===== CHUNK {index} =====")
        print(chunk.page_content)

        print("Metadata:", chunk.metadata)
