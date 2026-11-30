
import ollama

from task4.pdf_loader import extract_pdf_text, PDF_PATH
from task4.text_splitter import split_documents


EMBEDDING_MODEL = "nomic-embed-text"


def generate_embeddings(chunks):

    embedded_chunks = []

    for index, chunk in enumerate(chunks, start=1):

        response = ollama.embed(
            model=EMBEDDING_MODEL,
            input=chunk["text"]
        )

        embedded_chunks.append({
            "text": chunk["text"],
            "page": chunk["page"],
            "embedding": response["embeddings"][0]
        })

        print(f"Generated embedding: {index}/{len(chunks)}")

    return embedded_chunks


if __name__ == "__main__":

    pages = extract_pdf_text(PDF_PATH)
    chunks = split_documents(pages)

    results = generate_embeddings(chunks)

    print("\nEmbedding generation successful!")
    print("Total embeddings:", len(results))
    print("Embedding dimensions:", len(results[0]["embedding"]))
