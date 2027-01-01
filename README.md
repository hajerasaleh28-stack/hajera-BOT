# AI Chatbot

An AI-powered conversational chatbot built using Python, Streamlit, and the Groq API.

## Features

- Interactive chatbot interface.
- AI-powered responses using Groq.
- Supports multiple conversations.
- Saves chat history permanently using SQLite.
- Upload and summarize PDF documents.
- Read DOCX and TXT files.
- Upload images and ask questions about them.
- ChatGPT-inspired interface with a sidebar.

## Technologies Used

- Python
- Streamlit
- Groq API
- SQLite
- PyPDF
- python-docx
- Pillow

## Project Structure

```text
AI CHATBOT/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── .streamlit/
    └── secrets.toml
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd "AI CHATBOT"
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Groq API key

Create a folder named `.streamlit` and inside it create `secrets.toml`.

Add:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Replace the placeholder with your own Groq API key.

**Never upload your API key to GitHub.**

### 6. Run the chatbot

```bash
streamlit run app.py
```

## Database

SQLite is used to store conversations and messages so that chat history remains available after restarting the application.

## Author

Developed as a conversational AI chatbot project using Python and open-source tools.