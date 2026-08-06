"""
suggested_questions.py
------------------------------------
Generate intelligent suggested questions
based on the uploaded document.
"""

import re
from langchain_core import documents
from langchain_core.prompts import ChatPromptTemplate

PROMPT = ChatPromptTemplate.from_template("""
You are an expert Research Paper Assistant.

Read the document below and generate EXACTLY 5 useful questions
that a user can ask about this document.

Rules:
- Questions MUST be answerable from the document.
- Do NOT invent information.
- Keep questions simple.
- Do NOT repeat questions.
- Return ONLY the questions.
- Do NOT write headings or explanations.

Document:

{context}
""")


def generate_suggested_questions(llm, documents):
    """
    Generate 5 suggested questions from uploaded document.
    """

    # Use first few chunks to understand the document
    # Select chunks from beginning, middle, and end
    sample_docs = []

    # Beginning
    sample_docs.extend(documents[:3])

    # Middle
    if len(documents) > 6:
        middle = len(documents) // 2
        sample_docs.extend(documents[middle:middle + 3])

# End
        sample_docs.extend(documents[-2:])

        # Create context
        context = "\n\n".join([doc.page_content for doc in sample_docs])

    chain = PROMPT | llm

    response = chain.invoke(
        {
            "context": context
        }
    )

    text = response.content.strip()

    questions = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove numbering like 1. 2. 3)
        line = re.sub(r"^\d+[\.\)]\s*", "", line)

        # Remove bullets
        line = re.sub(r"^[-•*]\s*", "", line)

        # Ignore unwanted lines
        if len(line) < 8:
            continue

        if "question" in line.lower() and ":" in line:
            continue

        questions.append(line)

    # Remove duplicates while preserving order
    unique_questions = []
    seen = set()

    for q in questions:
        if q.lower() not in seen:
            unique_questions.append(q)
            seen.add(q.lower())

    # Ensure only 5 questions
    return unique_questions[:5]