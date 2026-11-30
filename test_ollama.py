
from dotenv import load_dotenv
from openai import OpenAI
import os

# Load .env configuration
load_dotenv()

# Connect to Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# Select local model
model = "llama3.2"

# Send request
response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": "Say Hello! I am using Ollama."
        }
    ],
    temperature=0
)

print(response.choices[0].message.content)
