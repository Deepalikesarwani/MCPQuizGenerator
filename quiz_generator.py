# quiz_generator.py
import google.generativeai as genai
import json
import re

# Initialize Gemini with your API key
genai.configure(api_key=API_KEY)

def generate_quiz(text_list, num_questions, quiz_type):
    """
    Generate quiz questions from scraped text using Gemini.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')

    context_text = "\n\n".join(text_list)

    # Prompt - clearly ask ONLY JSON output
    prompt = f"""
You are a quiz generator AI.

Generate {num_questions} quiz questions of type '{quiz_type}' from the following text.

Scraped text:
\"\"\"{context_text}\"\"\"

Output ONLY the JSON array (no extra text, explanation, or markdown).
If type == MCQ:
[
  {{
    "question": "...",
    "options": ["...", "...", "...", "..."],
    "answer": "..."
  }},
  ...
]
If type == Type-in:
[
  {{
    "question": "...",
    "answer": "..."
  }},
  ...
]
"""

    response = model.generate_content(prompt)

    # Print what Gemini replied for debug
    print("Gemini raw response:", response.text)

    # Try to parse directly
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        print("Direct parse failed. Trying regex extraction...")

        # Extract JSON array part with regex
        matches = re.findall(r'\[\s*{.*?}\s*\]', response.text, re.DOTALL)
        if matches:
            try:
                return json.loads(matches[0])
            except Exception as e:
                print(f"Regex parse failed: {e}")
                return []
        else:
            print("No JSON found in Gemini response.")
            return []
