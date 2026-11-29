import os
from google import genai
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

gemini = genai.Client(api_key=GEMINI_API_KEY)
tavily = TavilyClient(api_key=TAVILY_API_KEY)
MODEL = "gemini-3.1-flash-lite"

def search_web(question):
    response = tavily.search(question, max_results=5)
    return response["results"]

def write_answer(question, results):
    notes = ""
    for number, result in enumerate(results, start=1):
        notes += f"[{number}] {result['title']}\n{result['content']}\n\n"
    prompt = f"""You are a helpful research assistant.
Answer the question using only the notes below.
Use simple English. After each fact, add its source number, like [1].
If the notes do not have the answer, say so.

Question: {question}

Notes:
{notes}"""
    response = gemini.interactions.create(model=MODEL, input=prompt)
    return response.output_text

if __name__ == "__main__":

    print("Research Assistant (type 'quit' to stop)")

    while True:
        question = input("\nYour question: ").strip()

        if question.lower() == "quit":
            print("Goodbye!")
            break

        if question == "":
            continue

        try:
            print("Searching the web...")
            results = search_web(question)

            print("Writing the answer...")
            answer = write_answer(question, results)

            print("\nANSWER:\n" + answer)

        except Exception as error:
            print("Something went wrong:", error)
