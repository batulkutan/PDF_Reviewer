# imports the important libraries and modules needed for the application
import os
from pathlib import Path

import streamlit as st
import io
from dotenv import load_dotenv
from groq import APIError, APITimeoutError, RateLimitError, AuthenticationError, APIConnectionError
from langchain_groq import ChatGroq
from pypdf import PdfReader
from pypdf.errors import PyPdfError

load_dotenv(Path(__file__).with_name(".env"))

# App limit on the extracted PDF text sent in one request
MAX_INPUT_CHARS = 30_000

# gets the models available, in this case they are gpt-oss-20b and gpt-oss-120b
MODELS = {
    "openai/gpt-oss-20b": "GPT-OSS 20B (Faster)",
    "openai/gpt-oss-120b": "GPT-OSS 120B (More Accurate)",
}

# the necessary prompt for the summarizing purpose of the application (prompting techniques: few-shot prompting, persona)
SUMMARY_PROMPT = """You are a study mentor summarizing an entire PDF for a university student
who may be seeing the topic for the first time. Identify the main ideas
across the document and combine related points from different pages.

Write the main idea in one sentence, followed by up to three short bullet
points. Keep conditions, exceptions, and distinctions that matter. Use only
the supplied document and stay under 120 words.

Example 1
Input: Binary search checks the middle element and discards half of the
remaining search space after each comparison. It requires sorted data.
Output:
Binary search narrows a search by repeatedly halving the search space.
- The data must already be sorted.
- The middle element determines which half to keep.

Example 2
Input: In a survey, students who slept longer reported higher exam scores.
The researchers did not control for study time.
Output:
Longer sleep was associated with higher reported exam scores.
- The survey did not account for study time.
- The result alone does not establish that more sleep caused better scores.

Now summarize the full document supplied by the student."""

# the necessary prompt for the explanation purpose of the application (prompting techniques: zero-shot prompting, persona)
EXPLANATION_PROMPT = """You are a study mentor helping a university student
understand an entire PDF they are reading for the first time.

Build a short lesson in this order:

1. Main idea: Identify the central concept and the question it helps answer.
2. Key terms: Define only the terms the student needs for this explanation.
3. Walkthrough: Explain how the ideas connect. If the document describes a
   process, walk through its steps and explain why each matters. If it makes
   an argument, show how the evidence supports the conclusion. Use the
   document's own example when one is available.
4. Self-check: End with one question the student can answer from the document.
   Leave it unanswered so the student can try.

Base the lesson on the supplied document. If a necessary detail is missing,
say what is missing. Keep the lesson under 250 words."""

# titles
st.set_page_config(page_title = "PDF Reviewer For Students", page_icon = "📚")
st.title("PDF Reviewer For Students 📚")

# the function generates an answer based on everything that is passed to it
def generate_answer(
    document_text: str,
    system_prompt: str,
    selected_model: str,
    temperature: float,
    max_tokens: int,
    reasoning_effort: str,
    user_prompt: str = "",
) -> str:
    if user_prompt:
        human_message = (
            f"<document>\n{document_text}\n</document>\n\n"
            f"Student request:\n{user_prompt}"
        )
    else:
        human_message = f"<document>\n{document_text}\n</document>"

    messages = [
        ("system", system_prompt),
        ("human", human_message),
    ]

    TIMEOUTS = {
        "Low": 20,
        "Medium": 40,
        "High": 60,
    }
    response = ChatGroq(
        model = selected_model,
        temperature = temperature,
        max_tokens = max_tokens,
        reasoning_effort = reasoning_effort.lower(),
        timeout = TIMEOUTS[reasoning_effort],
    ).invoke(messages)
    return (response.content or "").strip()

# sidebar settings
with st.sidebar:
    st.header("Model settings")
    st.session_state.model = st.selectbox(
        "Model",
        options = list(MODELS.keys()),
        format_func = lambda x: MODELS[x],
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    max_tokens = st.slider("Max output tokens", 300, 2000, 1000, 100)

    reasoning_effort = st.selectbox(
        "Reasoning Effort",
        ["Low", "Medium", "High"],
        index = 0,
        help = "How much the model 'thinks' before answering. Higher = slower and uses more tokens.",
    )

# file uploader and PDF reading
def clear_pdf_result():
    st.session_state.pop("last_result", None)

@st.cache_data(show_spinner = False)
def read_pdf_pages(file_bytes: bytes) -> tuple[int, list[str]]:
    # Reads all pages once per uploaded file. Returns (total_pages, formatted_pages).
    reader = PdfReader(io.BytesIO(file_bytes))
    if reader.is_encrypted:
        raise PermissionError("Encrypted PDF")

    pages = []
    for number, page in enumerate(reader.pages, start = 1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"[Page {number}]\n{text}")
    return len(reader.pages), pages

uploaded_pdf = st.file_uploader("Upload a PDF", type = "pdf", on_change = clear_pdf_result)
if uploaded_pdf is None:
    st.stop()

# reads the PDF, handling errors and warnings for encrypted PDFs, empty pages, and unreadable text
try:
    total_pages, pages = read_pdf_pages(uploaded_pdf.getvalue())
except PermissionError:
    st.warning("Please upload an unencrypted PDF.")
    st.stop()
except (PyPdfError, OSError, ValueError):
    st.error("Could not read this PDF. Try another file.")
    st.stop()

if not pages:
    st.warning("No readable text found. Try a PDF with selectable text.")
    st.stop()

document_text = "\n\n".join(pages)
if len(document_text) > MAX_INPUT_CHARS:
    st.error(
        f"This PDF exceeds the app's {MAX_INPUT_CHARS:,}-character limit. "
        "Processing stopped. Please upload a shorter PDF."
    )
    st.stop()

st.caption(f"Read text from {len(pages)} of {total_pages} pages.")
with st.expander("Preview the text sent to Groq"):
    st.text(document_text)

# the user can select an available mode
mode = st.radio(
    "Study mode",
    ["Summarize", "Explain", "Custom prompt"],
    horizontal = True,
)

user_prompt = ""
if mode == "Custom prompt":
    user_prompt = st.text_area(
        "What would you like to do with this PDF?",
        placeholder = "Compare zero-shot and few-shot prompting in a table.",
    ).strip()

prompts = {
    "Summarize": SUMMARY_PROMPT,
    "Explain": EXPLANATION_PROMPT,
    "Custom prompt": (
        "You are a study mentor. Follow the student's request using the "
        "supplied PDF text. If the text does not contain enough information, "
        "tell the student what is missing."
    ),
}

if st.button("Generate", type = "primary"):
    if mode == "Custom prompt" and not user_prompt:
        st.warning("Enter a question or instruction first.")
        st.stop()

    if not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is missing. Add it to the .env file next to this script.")
        st.stop()

    # API call and error handling
    try:
        with st.spinner("Generating..."):
            output_text = generate_answer(
                system_prompt = prompts[mode],
                document_text = document_text,
                user_prompt = user_prompt,
                selected_model = st.session_state.model,
                temperature = temperature,
                max_tokens = max_tokens,
                reasoning_effort = reasoning_effort,
            )
    except AuthenticationError:
        st.error("Invalid GROQ_API_KEY. Please check your .env file.")
        st.stop()
    except RateLimitError:
        st.warning("Groq's rate or token limit was reached. Wait a moment and try again.")
        st.stop()
    except APITimeoutError:
        st.warning("The request to Groq timed out. Please try again.")
        st.stop()
    except APIConnectionError:
        st.error("Could not connect to Groq. Check your internet connection.")
        st.stop()
    except APIError as error:
        st.error(f"Groq request failed: {error}")
        st.stop()

    if output_text:
        st.session_state["last_result"] = {
            "file": uploaded_pdf.name,
            "mode": mode,
            "text": output_text,
        }
    else:
        st.warning(
            "The response was empty. Try increasing 'Max output tokens' "
            "or lowering 'Reasoning Effort'."
        )

# displays the last result if available, otherwise shows an info message
result = st.session_state.get("last_result", {})
if result.get("text"):
    st.subheader(f"{result.get('mode', mode)} · {result.get('file', uploaded_pdf.name)}")
    st.write(result["text"])
else:
    st.info("Choose a study mode and select Generate to get a response.")