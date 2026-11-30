
import chromadb

from task4.pdf_loader import extract_pdf_text, PDF_PATH
from task4.text_splitter import split_documents
from task4.embedding import generate_embeddings


# Create a persistent ChromaDB database
client = chromadb.PersistentClient(
    path="./data/chroma_db"
)

# Create or access a collection
collection = client.get_or_create_collection(
    name="helpdesk_manual"
)


def store_embeddings(embedded_chunks):

    for index, chunk in enumerate(embedded_chunks):

        collection.upsert(
            ids=[f"chunk_{index}"],
            documents=[chunk["text"]],
            embeddings=[chunk["embedding"]],
            metadatas=[{
                "page": chunk["page"]
            }]
        )

    print("Embeddings stored successfully!")


if __name__ == "__main__":

    pages = extract_pdf_text(PDF_PATH)

    chunks = split_documents(pages)

    embedded_chunks = generate_embeddings(chunks)

    store_embeddings(embedded_chunks)

    print("Total stored documents:", collection.count())
