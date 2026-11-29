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


from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

def search_web(question):

    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    yesterday = today - timedelta(days=1)

    question_lower = question.lower()

    # Special search for yesterday's current affairs
    if "current affairs" in question_lower and "yesterday" in question_lower:

        target_date = yesterday.strftime("%d %B %Y")

        query = (
            f"India yesterday current affairs major news headlines "
            f"national international politics economy science sports "
            f"on {target_date}"
        )

        response = tavily.search(
            query=query,
            topic="news",
            search_depth="advanced",
            start_date=yesterday.isoformat(),
            end_date=today.isoformat(),
            max_results=10,
            include_raw_content=True
        )

    # General search for other questions
    else:
        response = tavily.search(
            query=question,
            search_depth="advanced",
            max_results=5
        )

    return response.get("results", [])


def write_answer(question, results):

    if not results:
        return "No relevant news articles were found. Please try again."

    notes = ""

    for number, result in enumerate(results, start=1):

        title = result.get("title", "Unknown title")
        content = result.get("raw_content") or result.get("content", "")
        url = result.get("url", "No URL available")
        published = result.get("published_date", "Date not available")

        notes += f"""
Source [{number}]
Title: {title}
Published: {published}
Content: {content}
URL: {url}

"""

    prompt = f"""
You are an accurate AI current affairs assistant.

Answer the user's question using the supplied news sources.

Rules:
1. Use only information supported by the sources.
2. Do not invent news or events.
3. Prioritize articles published on the requested date.
4. Organize news into national, international,
   economy, science and technology, and sports.
5. Explain each important news item in simple English.
6. Include the source URL for each news item.
7. If the sources are insufficient, clearly say so.

Question: {question}

News sources:
{notes}
"""

    response = gemini.interactions.create(
        model=MODEL,
        input=prompt
    )

    return response.output_text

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
