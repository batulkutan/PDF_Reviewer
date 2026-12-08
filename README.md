# PDF Reviewer For Students 📚

This project was developed for the final project of a university *Introduction to Generative AI* course. 

**PDF Reviewer For Students** is a study app by using the Streamlit framework. It helps university students review PDF documents using Groq's `GPT-OSS 20B` and `GPT-OSS 120B` models. It extracts selectable text from all readable pages with `pypdf` (up to 30,000 characters), caches the extracted pages, and offers three study modes: **Summarize** (a one sentence main idea with up to three bullet points under 120 words), **Explain** (a four step lesson under 250 words ending with an unanswered self-check question), and **Custom prompt** (free-form questions about the PDF). The prompts apply the **3C principle** (Clarity, Context, Constraints) alongside a **study mentor** persona, using **few-shot prompting** for Summarize, **zero-shot prompting** for Explain and Custom prompt, and `<document>` tags to separate PDF text from user instructions. From the sidebar, students can adjust the model, `Temperature` (default `0.3`), `Max output tokens`, and `Reasoning Effort` (`Low`, `Medium`, `High` with dynamic `20s/40s/60s` timeouts), while built-in error handling covers encrypted, unreadable, image only, or oversized PDFs as well as API key, rate limit, connection, timeout, and empty response issues.

---

## Setup & Running Locally

### 1. Clone the repository
```bash
git clone https://github.com/batulkutan/PDF_Reviewer.git
cd PDF_Reviewer
```

### 2. Set up the Anaconda environment
1. If you do not have Anaconda installed, download it from the [Anaconda Download Page](https://www.anaconda.com/download).
2. Open **Anaconda Prompt**, navigate to the cloned `PDF_Reviewer` folder, and create/activate a virtual environment:
   ```bash
   conda create --name genai python=3.10
   conda activate genai
   ```

> **Note:** If Anaconda Prompt displays a solver error upon opening, navigate to `C:\Users\<your_username>\anaconda3\Lib\site-packages` and delete the following folders:
> - `conda_libmamba_solver-24.1.0.dist-info`
> - `libmambapy-2.0.5.dist-info`

### 3. Install dependencies
With the `genai` environment active inside the project directory, run:
```bash
pip install -r requirements.txt
```

### 4. Configure your Groq API key
Create a `.env` file in the same directory as `PDFreviewer.py` (or copy `.env.example` to `.env`) and add your API key from the [Groq Console](https://console.groq.com/keys):
```env
GROQ_API_KEY = your_groq_api_key_here
```

### 5. Run the application
```bash
python -m streamlit run PDFreviewer.py
```