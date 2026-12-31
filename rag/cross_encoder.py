
from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Load model once and reuse it
_model = None


def get_cross_encoder():

    global _model

    if _model is None:
        print("Loading Cross-Encoder model...")

        _model = CrossEncoder(
            MODEL_NAME,
            device="cpu"
        )

    return _model


def rerank_documents(question, documents, top_k=3):

    if not documents:
        return []

    model = get_cross_encoder()

    pairs = [
        (question, document.page_content)
        for document, _ in documents
    ]

    scores = model.predict(pairs)

    ranked_results = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        (document, float(score))
        for (document, _), score in ranked_results[:top_k]
    ]
