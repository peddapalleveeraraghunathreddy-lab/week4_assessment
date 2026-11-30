
from types import SimpleNamespace
from unittest.mock import patch

from task2.extractor import extract_ticket

# First response: invalid urgency
invalid_json = """
{
    "customer_name": "Rahul",
    "product": "Payment App",
    "issue_type": "Technical",
    "urgency": 8,
    "summary": "Application crashes"
}
"""

# Second response: corrected urgency
valid_json = """
{
    "customer_name": "Rahul",
    "product": "Payment App",
    "issue_type": "Technical",
    "urgency": 5,
    "summary": "Application crashes"
}
"""

responses = [
    SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=invalid_json)
            )
        ]
    ),
    SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=valid_json)
            )
        ]
    )
]

with patch(
    "task2.extractor.client.chat.completions.create",
    side_effect=responses
):
    result = extract_ticket(
        "Rahul says his Payment App crashes.",
        max_attempts=3
    )

print("\nRetry Test Result:")
print(result)
