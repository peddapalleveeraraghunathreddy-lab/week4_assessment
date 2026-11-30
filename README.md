
# Week 4 – GenAI Application Development

## Project: HelpDesk Pro – Mini Support Assistant

### Project Overview
HelpDesk Pro is a GenAI-powered customer support assistant developed using Python, Ollama, FastAPI, ChromaDB, and SQLite.

It supports ticket classification, structured data extraction, customer and order information retrieval, and product-manual question answering.

## Technologies Used
- Python
- Ollama (Llama 3.2)
- OpenAI-compatible API
- Pydantic
- FastAPI
- ChromaDB
- SQLite
- LangChain Text Splitters
- PyMuPDF

## Project Tasks

### Task 1 – Prompt Engineering
- Created two classifier prompts.
- Prepared a golden dataset containing 12 tickets.
- Evaluated classification accuracy for both prompt versions.

### Task 2 – Structured Output
- Created a Pydantic TicketInfo model.
- Extracted structured information from support tickets.
- Implemented JSON validation and retry handling.

### Task 3 – Tool Calling
- Implemented get_customer(customer_id).
- Implemented get_order_status(order_id).
- Tested multiple tool calls and error handling.

### Task 4 – RAG Assistant API
- Extracted text from the product manual PDF.
- Split documents into chunks of 512 characters with 50-character overlap.
- Generated embeddings using nomic-embed-text.
- Stored embeddings in ChromaDB.
- Implemented the POST /ask endpoint.
- Implemented the POST /classify endpoint.
- Implemented the POST /chat endpoint combining RAG and tool calling.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API health check |
| POST | /ask | Product manual question answering |
| POST | /classify | Ticket classification |
| POST | /chat | Combined RAG and tool calling |

## Running the Project

### 1. Activate virtual environment

```powershell
.\.venv312\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Start Ollama

Make sure Ollama is running and the required models are downloaded:

```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 4. Start FastAPI

```powershell
python -m uvicorn task4.api:app --reload
```

### 5. Open API documentation

http://127.0.0.1:8000/docs

## Testing
The project includes tests for:
- Ticket classification
- Pydantic validation and retry
- Customer and order tool calling
- Answerable and unanswerable RAG questions
- Combined RAG and tool calling

## Conclusion
This project demonstrates practical implementation of prompt engineering, structured output, tool calling, retrieval-augmented generation, and FastAPI integration.
