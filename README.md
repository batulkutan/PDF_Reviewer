# PDF Reviewer

**PDF Reviewer** is a Streamlit-based generative AI study assistant that helps university students understand, summarize, and query PDF documents using open-weight reasoning models through the Groq API.

---

## Features

- **Full-PDF Text Extraction:** Reads all selectable text across pages using `pypdf`, tags page numbers (`[Page N]`), and caches extraction with `@st.cache_data` so UI interactions do not re-parse the file.
- **Three Study Modes:**
  - **Summarize:** Produces a one-sentence main idea followed by up to three concise bullet points while preserving key conditions and exceptions (under 120 words).
  - **Explain:** Builds a structured four-part mini-lesson (*Main idea*, *Key terms*, *Walkthrough*, and an unanswered *Self-check* question) for a first-time reader (under 250 words).
  - **Custom Prompt:** Lets the student ask custom questions or request specific formats (e.g., comparison tables) grounded in the uploaded PDF.
- **Configurable Model Parameters:** Sidebar controls for model selection (`GPT-OSS 20B` vs. `GPT-OSS 120B`), `Temperature`, `Max output tokens`, and `Reasoning Effort` (`low`, `medium`, `high`).
- **Text Preview & Session Management:** Displays an expandable preview of the extracted text sent to the model and automatically clears previous outputs when a new PDF is uploaded.

---

## Prompt Engineering Techniques Used

The prompts are designed around the course's core prompt engineering principles:

1. **The 3C Principle (Clarity, Context, Constraints):**
   - *Clarity:* Explicit task instructions and ordered output sections.
   - *Context:* Target audience defined as a university student encountering the topic for the first time.
   - *Constraints:* Strict word limits (120 words for summaries, 250 words for explanations), source-only grounding (*use only the supplied document*), and explicit instructions to report missing information rather than guessing.
2. **Persona-Based Prompting:** Across all modes, the model is assigned the role of a **study mentor**, shaping an accessible, educational, and accurate tone.
3. **Few-Shot Prompting (`Summarize` mode):** Includes two input–output examples demonstrating the exact output structure and how important caveats (such as preconditions or correlation vs. causation) must be preserved.
4. **Zero-Shot Structured Prompting (`Explain` and `Custom prompt` modes):** Guides the model with clear structural rules and boundaries without example bias.
5. **Source Delimiting:** Extracted PDF content is wrapped inside `<document>...</document>` tags within a single user message so source text stays clearly separated from student instructions.

---

## Design Decisions & Error Handling

- **Low Default Temperature (`0.3`):** Chosen to favor factual faithfulness to the uploaded PDF over creative variation, while still allowing adjustment between `0.0` and `1.0`.
- **Dynamic Request Timeouts:** Higher reasoning effort requires longer generation time, so request timeouts scale automatically with `Reasoning Effort` (`20s` for `low`, `40s` for `medium`, `60s` for `high`).
- **Input Size Guardrail:** Enforces a `30,000`-character single-request limit (`MAX_INPUT_CHARS`) and stops gracefully with a clear message before hitting unexpected upstream payload errors.
- **Comprehensive Error Handling:**
  - *PDF validation:* Handles encrypted PDFs, corrupted/unreadable files, and scanned/image-only PDFs with no selectable text.
  - *Input & environment checks:* Warns on empty custom prompts and missing `.env` configuration.
  - *API resilience:* Separately catches and reports `AuthenticationError`, `RateLimitError`, `APITimeoutError`, `APIConnectionError`, general `APIError` exceptions, and empty responses caused by tight token budgets under high reasoning effort.

---

## Setup & Running Locally

### Setting Up The Environment

#### Installing Anaconda:
[Anaconda Download Page](https://www.anaconda.com/download)

If the Anaconda Prompt displays an error after opening, navigate to the path ```C:\Users\pc_name\anaconda3\Lib\site-packages``` and delete the following folders:
*conda_libmamba_solver-24.1.0.dist-info* 
*libmambapy-2.0.5.dist-info*

### 1. Clone the repository
```bash
git clone https://github.com/batulkutan/PDF_Reviewer.git
cd PDF_Reviewer
```

##### Open the Anaconda Prompt

2) ```conda activate genai```
3) ```pip install -r requirements.txt```

### 1. Clone the repository
```bash
git clone https://github.com/batulkutan/PDF_Reviewer.git
cd PDF_Reviewer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure your Groq API key
Create a `.env` file in the same directory as `PDFreviewer.py` (or copy `.env.example` to `.env`) and add your key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the application
```bash
streamlit run PDFreviewer.py
```