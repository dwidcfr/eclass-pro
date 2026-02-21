import streamlit as st
import os
import json
from openai import OpenAI

# === Config ===
DB_FILE = "db.json"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === OpenAI Setup ===
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# === Fixed Professor/Course ===
PROF_NAME = "Prof Calculus"
COURSE_NAME = "Calculus"


# === JSON Helpers ===
def read_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"submissions": []}, f)
    with open(DB_FILE, "r") as f:
        return json.load(f)


def write_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


# === AI Recommendation (Links + short explanations) ===
def ai_recommend_links(file_path, prof_comment):
    if not client:
        return "Set `OPENAI_API_KEY` in your `.env` file to enable AI recommendations."
    try:
        with open(file_path, "r") as f:
            content = f.read()
    except Exception:
        content = ""

    prompt = f"""
You are a teaching assistant.
Student homework: {content}
Professor comment: {prof_comment or 'No comment'}

Provide 3-5 educational video links (YouTube or other sites) that help the student improve.
Include a **1-2 line explanation** for each link. Output in markdown with clickable links.
"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI could not generate recommendations: {str(e)}"


# === Session State ===
for key in ["role", "student_name"]:
    if key not in st.session_state:
        st.session_state[key] = "" if key != "role" else None

# === ROLE SELECTION ===
if st.session_state.role is None:
    st.markdown("<h1 style='text-align:center'>E-Class Prototype</h1>", unsafe_allow_html=True)
    st.write("Select your role:")
    col1, col2 = st.columns(2)
    if col1.button("Student"):
        st.session_state.role = "Student"
    if col2.button("Professor"):
        st.session_state.role = "Professor"

# === STUDENT PAGE ===
elif st.session_state.role == "Student":
    st.subheader("Student Dashboard")
    st.session_state.student_name = st.text_input("Your Name", st.session_state.student_name)

    uploaded_file = st.file_uploader("Upload Homework (.txt)", type=["txt"])
    if st.button("Submit Homework") and uploaded_file and st.session_state.student_name:
        file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        db = read_db()
        db["submissions"].append({
            "student": st.session_state.student_name,
            "filename": uploaded_file.name,
            "prof_comment": None,
            "grade": None,
            "ai_recommendation": None,
            "prof_name": PROF_NAME,
            "course": COURSE_NAME
        })
        write_db(db)
        st.success("Homework uploaded!")

    st.markdown("### Your Submissions")
    db = read_db()
    subs = [s for s in db["submissions"] if s["student"] == st.session_state.student_name]
    if subs:
        for idx, s in enumerate(subs):
            with st.expander(f"{s['filename']}"):
                st.write(f"**Grade:** {s['grade'] or '-'}")
                st.write(f"**Professor Comment:** {s['prof_comment'] or '-'}")
                if s.get("ai_recommendation"):
                    st.markdown(f"**AI Video Recommendations:**\n{s['ai_recommendation']}")
                else:
                    st.write("**AI Video Recommendations:** -")
    else:
        st.info("No submissions yet.")

    if st.button("Logout"):
        st.session_state.role = None
        st.session_state.student_name = ""

# === PROFESSOR PAGE ===
elif st.session_state.role == "Professor":
    st.subheader(f"{PROF_NAME} Dashboard - {COURSE_NAME}")
    st.markdown("### Student Submissions")
    db = read_db()
    subs = [s for s in db["submissions"] if s["prof_name"] == PROF_NAME and s["course"] == COURSE_NAME]

    if subs:
        for idx, s in enumerate(subs):
            with st.expander(f"{s['student']} - {s['filename']}"):
                prof_comment = st.text_area(
                    "Comment",
                    value=s.get("prof_comment") or "",
                    key=f"comment_{idx}_{s['filename']}"
                )
                grade = st.selectbox(
                    "Grade",
                    options=["A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"],
                    index=(["A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"].index(s.get("grade")) if s.get(
                        "grade") else 0),
                    key=f"grade_{idx}_{s['filename']}"
                )
                if st.button("Save & Generate AI Video Recommendations", key=f"save_{idx}_{s['filename']}"):
                    s["prof_comment"] = prof_comment
                    s["grade"] = grade
                    file_path = os.path.join(UPLOAD_FOLDER, s["filename"])
                    s["ai_recommendation"] = ai_recommend_links(file_path, prof_comment)
                    write_db(db)
                    st.success(f"Saved {s['filename']} and generated AI video recommendations")
    else:
        st.info("No submissions yet.")

    if st.button("Logout"):
        st.session_state.role = None
