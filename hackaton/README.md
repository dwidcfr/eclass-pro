# E-Class Prototype

A minimal **Streamlit** web app for a hackathon-style e-learning prototype: students submit homework, professors grade and add comments, and **AI** suggests educational video links to help students improve.

## Features

- **Role-based UI**: Student or Professor (choose at login)
- **Students**: Upload homework (`.txt`), view submissions, grades, professor comments, and AI video recommendations
- **Professors**: View submissions, add comments, assign grades (A+–F), and generate AI-powered video recommendations per submission
- **AI recommendations**: Uses OpenAI (GPT) to suggest 3–5 educational videos with short explanations based on homework content and professor feedback
- **Simple storage**: JSON file (`db.json`) for submissions; no database required

## Project structure

```
hackaton/
├── app.py              # Main Streamlit app (Student/Professor flows)
├── main.py             # Entry point: runs the app
├── db.json             # Submissions data (create from db.example.json if missing)
├── db.example.json     # Example empty DB for new clones
├── uploads/            # Uploaded homework files (created automatically)
├── requirements.txt
├── .env.example        # Copy to .env and add your OpenAI API key
└── README.md
```

## Requirements

- Python 3.10+
- [OpenAI API key](https://platform.openai.com/api-keys) (for AI recommendations)

## Setup

> **Uploading to GitHub?** Use **git** (clone → push) so only project files are sent. If you use the GitHub website “upload files”, upload only the project folder **without** `venv/` or `.idea/` (they have hundreds of files and can trigger “upload fewer than 100 at a time”).

1. **Clone and enter the repo**
   ```bash
   git clone <your-repo-url>
   cd hackaton
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   # or: venv\Scripts\activate   # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

5. **Optional: start with empty submissions**
   If you want a clean DB instead of any existing `db.json`:
   ```bash
   cp db.example.json db.json
   ```

## Run

```bash
python main.py
```

Or directly:

```bash
streamlit run app.py
```

Then open the URL shown in the terminal (usually `http://localhost:8501`).

## Usage

1. Open the app and choose **Student** or **Professor**.
2. **Student**: Enter your name, upload a `.txt` homework file, submit. Check “Your Submissions” for grades, comments, and AI video recommendations.
3. **Professor**: Open each submission, add a comment, set a grade, and click **Save & Generate AI Video Recommendations** to create personalized video links for the student.

## Configuration

- **Professor/Course**: In `app.py`, `PROF_NAME` and `COURSE_NAME` are fixed (e.g. `Prof Calculus`, `Calculus`). Change them to match your scenario.
- **OpenAI**: The app uses `gpt-4o-mini` by default. You can change the model in the `ai_recommend_links()` call in `app.py`.

## License

MIT
