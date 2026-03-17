# app.py
import streamlit as st
import asyncio
from scraper import scrape_urls
from quiz_generator import generate_quiz
import json

st.set_page_config(page_title="🧠 Web Quiz Generator")

st.title("🧠 Web Quiz Generator")
st.write("Enter URLs to scrape content and generate quiz questions!")

# Input URLs
urls_input = st.text_area("Enter one or more URLs (one per line):")

# Quiz settings
num_questions = st.number_input("Number of questions to create:", min_value=1, max_value=50, value=5)
quiz_type = st.selectbox("Select quiz type:", ["MCQ", "Type-in"])

if st.button("Generate Quiz"):
    urls = [url.strip() for url in urls_input.split("\n") if url.strip()]
    if not urls:
        st.error("❗ Please enter at least one valid URL.")
    else:
        st.info("⏳ Scraping content and generating quiz... please wait.")

        # Run the async scraping function
        try:
            scraped_texts = asyncio.run(scrape_urls(urls))
            quiz = generate_quiz(scraped_texts, num_questions, quiz_type)
            st.success("✅ Quiz generated successfully!")

            # Display quiz
            for idx, q in enumerate(quiz, 1):
                st.markdown(f"**Q{idx}: {q['question']}**")
                if quiz_type == "MCQ":
                    st.write("Options:", q["options"])
                    st.write("Correct answer:", q["answer"])
                else:
                    st.write("Answer:", q["answer"])

            # Download option as JSON
            quiz_json = json.dumps(quiz, indent=2)
            st.download_button(
                label="📥 Download quiz as JSON",
                data=quiz_json,
                file_name="quiz.json",
                mime="application/json"
            )
        except Exception as e:
            st.error(f"⚠️ Error: {e}")
