# 🧠 Smart Resume Analyzer (Offline AI Application)

Smart Resume Analyzer is an **AI-powered offline resume screening system** that compares resumes with a given Job Description and ranks candidates using **semantic similarity** and **NLP techniques**.  
The application is designed to work **100% offline**, making it suitable for academic environments, secure systems, and machines without internet access.

---

## 🚀 Key Features

- 📄 Upload and analyze **PDF / DOCX resumes**
- 🧠 Semantic similarity using **Transformer embeddings**
- 📊 Automatic resume ranking based on job relevance
- ⚡ Fast, CPU-only processing (no GPU required)
- 🖥️ Interactive and clean **Streamlit UI**
- 🔒 Works **fully offline** (no internet required)
- 📦 Bundled Python runtime for compatibility

---

## 🛠️ Technology Stack

| Component            | Technology                     |
| -------------------- | ------------------------------ |
| Programming Language | Python 3.10 (Bundled)          |
| User Interface       | Streamlit                      |
| NLP Model            | Sentence-Transformers (MiniLM) |
| ML Backend           | PyTorch (CPU)                  |
| File Parsing         | pdfplumber, python-docx        |
| Similarity Metric    | Cosine Similarity              |

---

## 📁 Project Structure

Smart-Resume-Analyzer/
│
├── python/ # Bundled Python 3.10 runtime
├── venv/ # Virtual environment (created during setup)
├── offline_packages/ # Offline dependency wheels (.whl)
│
├── app.py # Main Streamlit application
├── requirements.txt # Dependency list
├── setup.bat # One-time offline setup script
├── run.bat # Application launcher
└── README.md

yaml
Copy code

---

## 🔒 Offline Design (Important)

This project is designed to work **without relying on system Python or internet connectivity**.

### How offline execution is achieved:

- A **portable Python 3.10 runtime** is bundled inside the project
- All required libraries are pre-downloaded as `.whl` files
- Dependencies are installed locally into a virtual environment
- No external API calls or online downloads are required

This ensures:

- Consistent behavior across different machines
- No Python version conflicts
- Secure and reproducible execution

---

## ▶️ How to Run the Application

### 🔹 First-Time Setup (One Time Only)

1. Open the project folder
2. Double-click **`setup.bat`**
3. The script will:
   - Create a virtual environment
   - Install all dependencies **offline**
   - Use the bundled Python runtime

> ⚠️ Internet is **not required** during setup.

---

### 🔹 Running the Application (Every Time)

1. Double-click **`run.bat`**
2. The Streamlit app will start automatically
3. Open your browser at:
   http://localhost:8501

yaml
Copy code

---

## 🧑‍💻 How to Use

1. Launch the application using `run.bat`
2. Upload one or more resumes (PDF or DOCX)
3. Paste the Job Description into the input box
4. Click **Analyze**
5. View:

- Resume matching scores
- Candidate ranking
- Semantic relevance insights

---

## ❓ Troubleshooting

### ❌ Application does not start

✔ Ensure `setup.bat` was executed successfully

### ❌ “Virtual environment not found”

✔ Run `setup.bat` before running `run.bat`

### ❌ Python version issues

✔ This project uses **bundled Python**, system Python is ignored

---

## 🎓 Academic Relevance

This project demonstrates:

- Offline AI deployment
- NLP-based resume screening
- Dependency isolation
- Practical use of Transformer models
- End-to-end Streamlit application development

It is suitable for:

- Major projects
- Academic submissions
- Demonstrations
- Secure or offline environments

---

## 📜 License

This project is released under the **MIT License**.  
Free to use for academic and personal purposes.

---

## ✨ Final Note

This project focuses on **real-world deployment challenges** such as offline execution, reproducibility, and environment consistency — not just model accuracy.

Feel free to extend it with:

- Skill gap analysis
- Resume summarization
- Cloud-based deployment (Docker / APIs)

---
