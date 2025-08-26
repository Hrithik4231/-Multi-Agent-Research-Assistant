# 🔬 Multi-Agent Research Assistant  

An interactive **Streamlit-based AI research assistant** powered by **Google Gemini** and multiple specialized agents.  
This app helps students and researchers with **topic ideation, literature review, methodology design, plagiarism checks, citations, and report generation** — all in one place.  

---

## 🚀 Features  

### 🧠 AI-Powered Agents  
- **💡 Topic Ideation Agent** → Suggests creative, research-worthy topics.  
- **📚 Literature Review Agent** → Analyzes PDFs / URLs for insights, gaps, and trends.  
- **🔬 Methodology Designer Agent** → Designs complete research methodologies.  
- **🔍 Plagiarism Advisor Agent** → Checks for plagiarism risks and provides rewriting tips.  
- **📝 Citation Generator Agent** → Generates citations in APA, MLA, IEEE, Chicago formats.  
- **📄 Summary Generator Agent** → Compiles everything into a structured research report.  

### 📂 Document Support  
- Upload PDFs (processed with `pymupdf`)  
- Process online URLs (placeholder in current version)  

### 📥 Export Options  
- Download structured **DOCX reports** (topics, literature, methodology, citations, etc.)  

### 📊 Research Dashboard  
- View progress metrics: topics, methodologies, plagiarism checks, citations, etc.  

---

## 🛠️ Tech Stack  

- **Frontend:** [Streamlit](https://streamlit.io/)  
- **AI Models:** [Google Gemini](https://ai.google.dev/) via `google-generativeai` & `langchain-google-genai`  
- **PDF Processing:** `pymupdf`  
- **Document Generation:** `python-docx`  
- **Environment Management:** `python-dotenv`  

---

## 📦 Installation  

1. Clone the repository:  
   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>

2. Create a virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate   # Mac/Linux
   venv\Scripts\activate      # Windows

3. Install dependencies
   ```bash
   pip install -r requirements.txt

4. Set up environment variables
   • Create .env file in the project root
   • Add your Gemini API key:
   ```bash
   GEMINI_API_KEY=your_api_key_here


▶️ Usage
Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
• Upload a PDF or provide a URL
• Select an agent from the sidebar
• Ask your question in the chat box
• Generate and download a research report

⚠️ Notes

• The URL processing currently uses a placeholder (does not scrape real content yet).
• Only the first ~10,000 characters of PDF text are processed for safety.
• Make sure your .env file is not pushed to GitHub (.gitignore already covers it).

🙌 Future Improvements

✅ Real web scraping for URLs
✅ Integration with citation databases (CrossRef, PubMed)
✅ More advanced plagiarism detection (semantic similarity)
✅ Support for multiple export formats (PDF, Markdown)

👨‍💻 Author

Developed by Hrithik Raj Chauhan ✨
Contributions and suggestions are welcome!

