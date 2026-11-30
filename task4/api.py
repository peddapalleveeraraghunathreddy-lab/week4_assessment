
import json
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

from task4.rag import answer_question
from task3.tools import get_customer
from task3.database import get_order_status


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="HelpDesk Pro API",
    description="RAG, Ticket Classification and Tool Calling",
    version="1.0"
)


# --------------------------------------------------
# Ollama configuration
# --------------------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# --------------------------------------------------
# Prompt configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PROMPT_PATH = BASE_DIR / "prompts" / "classifier_v2.txt"


# --------------------------------------------------
# Request and response models
# --------------------------------------------------

class AskRequest(BaseModel):
    question: str


class Source(BaseModel):
    page: int


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


class ClassifyRequest(BaseModel):
    ticket: str


class ChatRequest(BaseModel):
    message: str


# --------------------------------------------------
# Tool definitions
# --------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Get customer details using customer ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "Customer ID"
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get order status using order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "Order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_manual",
            "description": "Search the HelpDesk Pro product manual for answers",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "Question about the product manual"
                    }
                },
                "required": ["question"]
            }
        }
    }
]


# --------------------------------------------------
# Tool execution
# --------------------------------------------------

def execute_tool(tool_name, arguments):

    if tool_name == "get_customer":
        return get_customer(**arguments)

    elif tool_name == "get_order_status":
        return get_order_status(**arguments)

    elif tool_name == "search_manual":
        return answer_question(arguments["question"])

    else:
        return {"error": f"Unknown tool: {tool_name}"}


# --------------------------------------------------
# Home endpoint
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "HelpDesk Pro API is running"
    }


# --------------------------------------------------
# RAG endpoint
# --------------------------------------------------

@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):

    result = answer_question(request.question)

    sources = [
        Source(page=page)
        for page in result["sources"]
    ]

    return AskResponse(
        answer=result["answer"],
        sources=sources
    )


# --------------------------------------------------
# Classification endpoint
# --------------------------------------------------

@app.post("/classify")
def classify_ticket(request: ClassifyRequest):

    system_prompt = PROMPT_PATH.read_text(
        encoding="utf-8"
    )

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
                "content": request.ticket
            }
        ]
    )

    category = response.choices[0].message.content.strip()

    return {
        "ticket": request.ticket,
        "category": category
    }


# --------------------------------------------------
# Combined RAG and Tool Calling endpoint
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):

    messages = [
        {
            "role": "system",
            "content": """
            You are HelpDesk Pro's intelligent customer support assistant.

            You can use these tools:
            1. get_customer: Retrieve customer details.
            2. get_order_status: Retrieve order information.
            3. search_manual: Search the product manual using RAG.

            Decide which tool or tools are needed based on the user's question.

            You may call multiple tools when necessary.

            Use tool results to answer accurately.
            Do not invent customer or order information.
            For manual questions, use only the information returned by search_manual.
            If the manual does not contain the answer, say: I don't know.
            """
        },
        {
            "role": "user",
            "content": request.message
        }
    ]

    collected_sources = []

    # Allow multiple rounds of tool calls
    for _ in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return {
                "message": request.message,
                "answer": assistant_message.content or "",
                "sources": [
                    {"page": page}
                    for page in sorted(set(collected_sources))
                ]
            }

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            try:
                result = execute_tool(
                    tool_name,
                    arguments
                )

                if tool_name == "search_manual":
                    collected_sources.extend(
                        result.get("sources", [])
                    )

            except Exception as error:
                result = {
                    "error": str(error)
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    default=str
                )
            })

    return {
        "message": request.message,
        "answer": "Unable to complete the request within the tool-call limit.",
        "sources": [
            {"page": page}
            for page in sorted(set(collected_sources))
        ]
    }
