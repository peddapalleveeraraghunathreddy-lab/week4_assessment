
import json
from openai import OpenAI

from task3.tools import get_customer
from task3.database import get_order_status


# Connect to Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# Tool definitions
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
                        "description": "The customer ID"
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
                        "description": "The order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    }
]


# Available Python functions
available_functions = {
    "get_customer": get_customer,
    "get_order_status": get_order_status
}


# Execute the selected tool
def execute_tool(tool_name, arguments):

    function = available_functions.get(tool_name)

    if function is None:
        return {"error": f"Unknown tool: {tool_name}"}

    try:
        return function(**arguments)

    except Exception as error:
        return {"error": str(error)}


# Chat with tool calling
def chat_with_tools(question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a customer support assistant. "
                "Use the available tools whenever customer or order "
                "information is requested. Do not invent information. "
                "If a tool returns an error, clearly tell the user "
                "that the requested record was not found."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # Allow multiple tool calls
    for attempt in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        message = response.choices[0].message

        # If no tool call, return final answer
        if not message.tool_calls:

            print("\nFinal Answer:")
            print(message.content)
            return message.content

        # Add assistant message containing tool calls
        messages.append(message.model_dump(exclude_none=True))

        # Execute each requested tool
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print("\nTool selected:", tool_name)
                print("Arguments:", arguments)

                result = execute_tool(
                    tool_name,
                    arguments
                )

            except json.JSONDecodeError:
                result = {
                    "error": "Invalid tool arguments"
                }

            print("Tool result:", result)

            # Send tool result back to the model
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    print("Maximum tool-calling attempts reached.")
    return None


# Main program
if __name__ == "__main__":

    print("\nTEST 1: Customer 2 and Order 1042")
    chat_with_tools(
        "Which plan is customer 2 on and where is order 1042?"
    )

    print("\nTEST 2: Unknown Tool")
    result = execute_tool(
        "get_employee",
        {"employee_id": 101}
    )
    print(result)

    print("\nTEST 3: Unknown Customer")
    chat_with_tools(
        "Which plan is customer 99 on?"
    )

    print("\nTEST 4: Unknown Order")
    chat_with_tools(
        "What is the status of order 9999?"
    )
