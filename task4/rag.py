
from openai import OpenAI

from task4.retriever import retrieve_documents


# Connect to Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


def answer_question(question):

    # Retrieve relevant chunks
    chunks = retrieve_documents(question, top_k=3)

    if not chunks:
        return {
            "answer": "I don't know.",
            "sources": []
        }

    # Combine retrieved text
    context = "\n\n".join(
        [
            f"Page {chunk['page']}:\n{chunk['text']}"
            for chunk in chunks
        ]
    )

    # Instructions for the LLM
    system_prompt = """
    You are a customer support assistant.

    Answer the user's question using ONLY the
    information provided in the context.

    Do not use outside knowledge.

    If the answer is not available in the context,
    respond exactly with:
    I don't know.

    Do not invent information.
    """

    # Generate answer
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""
                Context:
                {context}

                Question:
                {question}

                Answer:
                """
            }
        ]
    )

    answer = response.choices[0].message.content

    # Collect source page numbers
    sources = sorted(
        set(chunk["page"] for chunk in chunks)
    )

    return {
        "answer": answer,
        "sources": sources
    }


if __name__ == "__main__":

    question = "How can I reset my password?"

    result = answer_question(question)

    print("\nQuestion:", question)
    print("\nAnswer:", result["answer"])
    print("\nSources:", result["sources"])
