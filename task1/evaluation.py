
import json
from pathlib import Path
from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"

# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent

PROMPT_DIR = BASE_DIR / "prompts"
DATA_FILE = BASE_DIR / "data" / "golden.jsonl"


def load_prompt(version):

    prompt_file = PROMPT_DIR / f"classifier_{version}.txt"

    with open(prompt_file, "r", encoding="utf-8") as file:
        return file.read()


def load_golden_dataset():

    tickets = []

    with open(DATA_FILE, "r", encoding="utf-8") as file:

        for line in file:
            if line.strip():
                tickets.append(json.loads(line))

    return tickets


def classify_ticket(ticket, system_prompt):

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
                "content": ticket
            }
        ]
    )

    return response.choices[0].message.content.strip()


def run_eval(version):

    prompt = load_prompt(version)

    dataset = load_golden_dataset()

    correct = 0

    print(f"\nEvaluating Prompt {version.upper()}")

    for item in dataset:

        ticket = item["ticket"]
        expected = item["category"]

        predicted = classify_ticket(ticket, prompt)

        # Normalize the category response
        predicted = predicted.strip().lower()

        if predicted == expected.lower():
            correct += 1
            status = "PASS"
        else:
            status = "FAIL"

        print(f"Expected: {expected}")
        print(f"Predicted: {predicted}")
        print(f"Status: {status}")
        print("-" * 30)

    total = len(dataset)

    accuracy = (correct / total) * 100

    print(f"Correct: {correct}/{total}")
    print(f"Accuracy: {accuracy:.2f}%")

    return accuracy


if __name__ == "__main__":

    v1_accuracy = run_eval("v1")

    v2_accuracy = run_eval("v2")

    print("\nFINAL COMPARISON")

    print(f"V1 Accuracy: {v1_accuracy:.2f}%")
    print(f"V2 Accuracy: {v2_accuracy:.2f}%")
