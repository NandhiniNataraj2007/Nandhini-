from flask import Flask, render_template, request
from pypdf import PdfReader
from io import BytesIO
import re

app = Flask(__name__)

ROLE_SKILLS = {
    "Python Developer": [
        "python", "flask", "django", "api",
        "sql", "git", "debugging"
    ],
    "Web Developer": [
        "html", "css", "javascript", "react",
        "responsive design", "api", "git"
    ],
    "Data Analyst": [
        "python", "sql", "excel", "power bi",
        "tableau", "statistics", "pandas"
    ],
    "Java Developer": [
        "java", "oops", "collections",
        "jdbc", "spring", "sql", "git"
    ],
    "AI / ML Intern": [
        "python", "machine learning",
        "deep learning", "pandas", "numpy",
        "scikit-learn", "statistics"
    ]
}

SECTIONS = {
    "Education": ["education", "degree", "college"],
    "Skills": ["skills", "technical skills"],
    "Projects": ["projects", "project"],
    "Experience": ["experience", "internship"],
    "Certifications": ["certifications", "certification"],
    "Summary": ["summary", "objective"]
}


def extract_text(file):
    reader = PdfReader(BytesIO(file.read()))

    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""

    if not text.strip():
        raise ValueError("No readable text found in PDF.")

    return text


def analyze_resume(text, role):

    clean = re.sub(r"\s+", " ", text.lower())

    required = ROLE_SKILLS[role]

    found = [s for s in required if s in clean]
    missing = [s for s in required if s not in clean]

    sections_found = []
    sections_missing = []

    for section, words in SECTIONS.items():
        if any(word in clean for word in words):
            sections_found.append(section)
        else:
            sections_missing.append(section)

    skill_score = round(len(found) / len(required) * 60)

    section_score = round(
        len(sections_found) / len(SECTIONS) * 30
    )

    word_count = len(clean.split())

    length_score = 10 if word_count >= 120 else (
        5 if word_count >= 60 else 0
    )

    score = min(100, skill_score + section_score + length_score)

    suggestions = []

    if missing:
        suggestions.append(
            "Consider adding relevant skills if you have them: "
            + ", ".join(missing)
        )

    if "Projects" in sections_missing:
        suggestions.append("Add your academic or personal projects.")

    if "Experience" in sections_missing:
        suggestions.append("Add internship or practical experience if applicable.")

    if "Summary" in sections_missing:
        suggestions.append("Add a professional career objective.")

    suggestions.append(
        "Use clear headings and simple bullet points."
    )

    return {
        "score": score,
        "found": found,
        "missing": missing,
        "sections_found": sections_found,
        "sections_missing": sections_missing,
        "suggestions": suggestions,
        "role": role,
        "word_count": word_count
    }


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    error = None

    selected_role = "Python Developer"

    if request.method == "POST":

        selected_role = request.form.get("role")
        uploaded = request.files.get("resume")

        if selected_role not in ROLE_SKILLS:
            error = "Please select a valid job role."

        elif not uploaded or uploaded.filename == "":
            error = "Please upload your resume."

        elif not uploaded.filename.lower().endswith(".pdf"):
            error = "Please upload a PDF file."

        else:
            try:
                text = extract_text(uploaded)
                result = analyze_resume(text, selected_role)

            except Exception as e:
                error = str(e)

    return render_template(
        "index.html",
        result=result,
        error=error,
        roles=list(ROLE_SKILLS.keys()),
        selected_role=selected_role
    )


if __name__ == "__main__":
    app.run(debug=True)