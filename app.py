
import streamlit as st
from code import search_web, write_answer

# Page configuration
st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# Application title
st.title("🤖 AI Assistant")
st.write("Ask anything and get AI-powered answers.")

# User input
question = st.text_input("Enter your question:")

# Search button
if st.button("Search"):
    if question.strip():

        try:
            with st.spinner("Searching the web..."):

                # Get information from Tavily
                results = search_web(question)

            with st.spinner("Gemini is summarizing..."):

                # Generate answer using Gemini
                answer = write_answer(question, results)

            st.success("Answer generated!")

            st.subheader("Your Answer")
            st.write(answer)

        except Exception as e:
            st.error(f"Something went wrong: {e}")

    else:
        st.warning("Please enter a question.")
