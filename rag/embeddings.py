
from langchain_huggingface import HuggingFaceEmbeddings


MODEL_NAME = "BAAI/bge-base-en-v1.5"


def get_embedding_model():

    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_NAME,

        model_kwargs={
            "device": "cpu"
        },

        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 16
        }
    )

    return embeddings


if __name__ == "__main__":

    print("Loading BGE Base embedding model...")

    embeddings = get_embedding_model()

    test_text = "Total revenue is calculated using sales_amount."

    vector = embeddings.embed_query(test_text)

    print("\n===== BGE BASE TEST =====")
    print("Model:", MODEL_NAME)
    print("Embedding model loaded successfully!")
    print("Vector dimensions:", len(vector))
    print("First 5 values:", vector[:5])
