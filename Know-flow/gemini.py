import os
import asyncio
import httpx

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# Gemini API endpoint
API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL}:generateContent"
)

# Check API key
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

# Conversation history
conversation_history = []


async def generate_response(prompt):
    """Generate a response from the Gemini API based on the given prompt."""

    conversation_history.append({
        "role": "user",
        "parts": [{"text": prompt}]
    })

    payload = {
        "contents": conversation_history,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1000
        }
    }

    headers = {
        "x-goog-api-key": API_KEY,
        "Content-Type": "application/json"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(API_URL, json=payload, headers=headers)
            response.raise_for_status()
            response_data = response.json()

        candidates = response_data.get("candidates", [])

        if not candidates:
            print("Gemini API returned no candidates.")
            conversation_history.pop()
            return None

        parts = candidates[0].get("content", {}).get("parts", [])
        answer = "".join(
            part.get("text", "")
            for part in parts
            if "text" in part
        )

        if not answer:
            print("No readable text found in response")
            conversation_history.pop()
            return None

        conversation_history.append({
            "role": "model",
            "parts": [{"text": answer}]
        })
        return answer

    except httpx.HTTPStatusError as e:
        print("API HTTP Error:", e.response.status_code)
        print("Details:", e.response.text)

    except httpx.TimeoutException as e:
        print("API Timeout Error:", str(e))

    except httpx.RequestError as e:
        print("API Request Error:", str(e))

    except ValueError as e:
        print("Error:", str(e))

    if conversation_history and conversation_history[-1]["role"] == "user":
        conversation_history.pop()
    return None


async def main():
    print("=" * 45)
    print("Welcome to the Gemini API Chatbot!")
    print("=" * 45)

    print("Chat started.")
    print("Type 'exit' to end the chat.\n")

    while True:
        user_prompt = input("You: ").strip()

        if not user_prompt:
            continue

        if user_prompt.lower() == "exit":
            print("KnowFlow AI: Goodbye!")
            break

        answer = await generate_response(user_prompt)

        if answer:
            print("\nKnowFlow AI:", answer, "\n")


if __name__ == "__main__":
    asyncio.run(main())