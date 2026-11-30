
import json
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI


# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "tickets.json"


# Step 1: Define Pydantic model
class TicketInfo(BaseModel):

    customer_name: str = Field(
        description="Name of the customer"
    )

    product: str = Field(
        description="Name of the product"
    )

    issue_type: str = Field(
        description="Category of the customer issue"
    )

    urgency: int = Field(
        ge=1,
        le=5,
        description="Urgency level between 1 and 5"
    )

    summary: str = Field(
        description="Short summary of the issue"
    )


# Step 2: Extract ticket information
def extract_ticket(ticket, max_attempts=3):

    system_prompt = """
    You are a customer support information extraction assistant.

    Extract the following fields from the customer ticket:

    customer_name
    product
    issue_type
    urgency
    summary

    Return valid JSON only.

    Urgency must be an integer between 1 and 5.

    If information is missing, use "Not specified"
    for text fields.

    Urgency levels:
    1 = Very low
    2 = Low
    3 = Medium
    4 = High
    5 = Critical
    """

    feedback = ""

    # Step 3: Retry mechanism
    for attempt in range(1, max_attempts + 1):

        print(f"\nAttempt {attempt}")

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"Customer ticket:\n{ticket}"
            }
        ]

        if feedback:
            messages.append({
                "role": "user",
                "content": (
                    "Your previous JSON failed validation. "
                    "Correct the JSON using this error:\n"
                    + feedback
                    + "\nReturn the complete corrected JSON."
                )
            })

        try:

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0,
                response_format={"type": "json_object"}
            )

            json_output = response.choices[0].message.content

            # Step 4: Validate JSON using Pydantic
            validated_ticket = TicketInfo.model_validate_json(
                json_output
            )

            print("Validation successful!")

            return {
                "success": True,
                "data": validated_ticket.model_dump()
            }

        except ValidationError as error:

            feedback = str(error)

            print("Validation error:")
            print(feedback)

        except Exception as error:

            print(f"Extraction error: {error}")

            feedback = str(error)

    # Step 5: Return failure after all attempts
    return {
        "success": False,
        "error": "Failed to extract valid ticket information after 3 attempts."
    }


# Step 6: Process all five tickets
def main():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        tickets = json.load(file)

    for item in tickets:

        print("\n" + "=" * 50)
        print(f"Ticket ID: {item['id']}")
        print(f"Original Ticket: {item['ticket']}")

        result = extract_ticket(item["ticket"])

        print("\nFinal Result:")
        print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
