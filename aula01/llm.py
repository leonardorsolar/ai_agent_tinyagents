import os
import requests
import json

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]

# First API call with reasoning
response = requests.post(
  url="https://openrouter.ai/api/v1/chat/completions",
  headers={
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
  },
  data=json.dumps({
    "model": "nvidia/nemotron-3.5-super-vl:free",
    "messages": [
        {
          "role": "user",
          "content": "Qual a capital do Brasil?"
        }
      ],
    "reasoning": {"enabled": True}
  })
)



# Extract the assistant message with reasoning_details
response = response.json()
response = response['choices'][0]['message']

print("Assistant message:", response['content'])

