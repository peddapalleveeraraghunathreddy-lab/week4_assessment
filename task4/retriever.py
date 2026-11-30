
import ollama

from task4.vector_store import collection

EMBEDDING_MODEL = "nomic-embed-text"


def retrieve_documents(question, top_k=3):

    # Convert user question into an embedding
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=question
    )

    question_embedding = response["embeddings"][0]

    # Search ChromaDB for similar chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k
    )

    retrieved_chunks = []

    for i in range(len(results["documents"][0])):

        retrieved_chunks.append({
            "text": results["documents"][0][i],
            "page": results["metadatas"][0][i]["page"]
        })

    return retrieved_chunks


if __name__ == "__main__":

    question = "How can I reset my password?"

    results = retrieve_documents(question)

    print("\nUser Question:", question)
    print("\nRetrieved Documents:")

    for index, chunk in enumerate(results, start=1):

        print(f"\n--- Result {index} ---")
        print("Page:", chunk["page"])
        print(chunk["text"])
