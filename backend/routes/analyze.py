
from fastapi import Request
import os

try:
    import google.generativeai as genai
except ImportError:
    genai = None

# ---------------------- MAIN ANALYSIS ---------------------- #

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import fitz  # PyMuPDF
import asyncio

import re
import difflib
import textstat


# Optional: cached imports for grammar & spelling tools
try:
    import language_tool_python
    lang_tool = language_tool_python.LanguageTool("en-US")
except Exception:
    lang_tool = None

try:
    from spellchecker import SpellChecker
    spell = SpellChecker()
except Exception:
    spell = None


router = APIRouter(
    prefix="/api/resume",
    tags=["resume analyzer"],
)
# ---------------------- CONFIG DATA ---------------------- #
TECH_KEYWORDS = [
    "Python", "Java", "C++", "SQL", "NoSQL", "MongoDB", "PostgreSQL",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "Linux", "CI/CD",
    "Flask", "Django", "React", "Node.js", "TensorFlow", "PyTorch",
    "Scikit-learn", "Pandas", "NumPy", "REST API", "FastAPI"
]

SOFT_SKILLS = [
    "Leadership", "Teamwork", "Communication", "Problem Solving",
    "Time Management", "Adaptability", "Critical Thinking", "Collaboration"
]

KEYWORDS = TECH_KEYWORDS + SOFT_SKILLS
SKILLS = list(set(KEYWORDS))  # Deduplicate

WEIGHTS = {
    "contact": 10,
    "summary": 20,
    "skills": 30,
    "work": 25,
    "education": 10,
    "formatting": 5
}


# ---------------------- HELPERS ---------------------- #
def clean_resume_text(text: str) -> str:
    text = re.sub(r'[\r\n]+', '\n', text)
    text = re.sub(r'[•\*\-]\s*', ' ', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()


def extract_section(text: str, section_name: str) -> str:
    pattern = rf"{section_name}.*?(?=\n[A-Z][A-Za-z ]{{3,}}:|\Z)"
    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    return match.group(0).strip() if match else ""


def detect_section(text: str, section_names):
    return any(re.search(rf"\b{name}\b", text, re.IGNORECASE) for name in section_names)


def keyword_score(text):
    found = []
    for kw in KEYWORDS:
        if kw.lower() in text.lower():
            found.append(kw)
        else:
            for token in re.findall(r"\b[A-Za-z0-9+#]+\b", text):
                if difflib.SequenceMatcher(None, token.lower(), kw.lower()).ratio() > 0.8:
                    found.append(f"{kw} (approx)")
                    break
    return len(found), found


async def extract_text_from_pdf(file: UploadFile) -> str:
    from PyPDF2 import PdfReader
    pdf = PdfReader(file.file)
    text = ""
    for page in pdf.pages:
        text += page.extract_text() or ""
    return text


# ---------------------- MAIN ANALYSIS ---------------------- #
@router.post("/analyze/")
async def analyze_resume(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    # Step 1: Extract and clean text
    text = clean_resume_text(await extract_text_from_pdf(file))
    word_count = len(text.split())

    # Step 2: Section presence
    has_email = bool(re.search(r"[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}", text))
    has_phone = bool(re.search(r"\+?\d[\d\s\-()]{7,}\d", text))
    # Section header detection (stricter)
    summary_header_present = bool(re.search(r"\b(summary|objective|about me)\b", text, re.IGNORECASE))
    skills_header_present = bool(re.search(r"\bskills\b", text, re.IGNORECASE))
    work_header_present = bool(re.search(r"\b(experience|work history|employment|career)\b", text, re.IGNORECASE))
    edu_header_present = bool(re.search(r"\b(education|academic|qualification|degree)\b", text, re.IGNORECASE))
    has_summary = summary_header_present
    has_work = work_header_present
    has_edu = edu_header_present

    # Step 3: Extract sections
    experience_section = extract_section(text, "Experience")
    education_section = extract_section(text, "Education")

    # Step 4: Skills + fuzzy matching
    found_skills_exact = [s for s in SKILLS if s.lower() in text.lower()]
    tokens = re.findall(r"[A-Za-z0-9+#\-]{2,}", text)
    token_set = set(tokens)
    fuzzy_corrections = []
    for tok in token_set:
        if tok.lower() in [s.lower() for s in SKILLS]:
            continue
        match = difflib.get_close_matches(tok, SKILLS, n=1, cutoff=0.8)
        if match:
            fuzzy_corrections.append({"original": tok, "correction": match[0]})
    found_skills = list(set(found_skills_exact + [f["correction"] for f in fuzzy_corrections]))

    # Step 5: Quality checks
    strong_verbs = ["developed", "led", "implemented", "designed", "managed", "created", "optimized"]
    has_action_verbs = any(v in experience_section.lower() for v in strong_verbs)
    has_metrics = bool(re.search(r"\d+%|\$\d+|\d+\+|\d{4}", experience_section))
    readability = textstat.flesch_reading_ease(text) if text else 0

    # Step 6: Grammar/Spelling
    spelling_tips = []
    if lang_tool:
        matches = lang_tool.check(text)
        seen = set()
        for m in matches[:100]:
            err = text[m.offset:m.offset + m.errorLength].strip()
            if not m.replacements:
                continue
            suggestion = m.replacements[0]
            if not err or (err.lower(), suggestion.lower()) in seen:
                continue
            spelling_tips.append({
                "error": err,
                "suggestion": suggestion,
                "message": m.message
            })
            seen.add((err.lower(), suggestion.lower()))
    elif spell:
        words = re.findall(r"[A-Za-z]{2,}", text)
        misspelled = spell.unknown([w.lower() for w in words])
        for w in sorted(misspelled)[:30]:
            corr = spell.correction(w)
            if corr and corr != w:
                spelling_tips.append({"error": w, "suggestion": corr})

    # Step 7: Scoring
    contact_score = WEIGHTS["contact"] * (1.0 if has_email and has_phone else 0.5 if has_email or has_phone else 0)
    summary_score = WEIGHTS["summary"] * (1.0 if has_summary else 0.4)
    skills_score = WEIGHTS["skills"] * min(1.0, len(found_skills) / 8.0)
    work_score = WEIGHTS["work"] * (1.0 if has_work and has_action_verbs and has_metrics else 0.5 if has_work else 0)
    edu_score = WEIGHTS["education"] * (1.0 if has_edu else 0)

    total_score = int(round(contact_score + summary_score + skills_score + work_score + edu_score))
    total_score = max(0, min(100, total_score))

    # Step 8: Label
    label = (
        "Excellent" if total_score >= 85 else
        "Good" if total_score >= 70 else
        "Average" if total_score >= 50 else
        "Weak"
    )

    # Step 9: Formatting & suggestions
    formatting = []
    if not re.search(r'\n\s*[-•]', text):
        formatting.append("Use bullet points for clarity.")
    if word_count < 250:
        formatting.append("Resume seems short — add more details.")
    elif word_count > 1200:
        formatting.append("Resume is long — consider condensing.")
    if readability < 40:
        formatting.append("Simplify language for better readability.")
    if not re.search(r"(?i)(summary|objective).*(experience|work).*education", text, re.DOTALL):
        formatting.append("Reorder sections: Summary → Experience → Education.")

    # Step 10: Suggestions per category
    suggestions = []

    def add(category, tips):
        if tips:
            suggestions.append({"category": category, "count": len(tips), "tips": tips})

    add("Contact", [
        *([] if has_email else ["Add a professional email address."]),
        *([] if has_phone else ["Add a phone number for contact."])
    ])

    add("Professional Summary", [] if has_summary else [
        "Add a brief summary highlighting your strengths and goals."
    ])

    skills_tips = []
    if not found_skills:
        skills_tips.append("Add relevant technical and soft skills.")
    for corr in fuzzy_corrections:
        skills_tips.append(f"Possible skill typo: '{corr['original']}' → '{corr['correction']}'")
    add("Skills", skills_tips)

    work_tips = []
    if not has_work:
        work_tips.append("Add a Work Experience section.")
    elif not has_action_verbs:
        work_tips.append("Use strong action verbs (e.g., Developed, Implemented).")
    if not has_metrics:
        work_tips.append("Add quantifiable achievements (e.g., 'Increased sales by 20%').")
    add("Work History", work_tips)

    edu_tips = []
    if not has_edu:
        edu_tips.append("Add your educational background.")
    elif not re.search(r"\d{4}", education_section):
        edu_tips.append("Include graduation year for clarity.")
    add("Education", edu_tips)

    add("Formatting", formatting)

    if spelling_tips:
        grammar_msgs = [f"{s['error']} → {s['suggestion']} ({s['message']})" for s in spelling_tips]
        add("Spelling/Grammar", grammar_msgs[:30])

    # Step 11: Final feedback
    overall_feedback = (
        "Outstanding resume!" if total_score >= 85 else
        "Strong resume — polish formatting & examples." if total_score >= 70 else
        "Decent resume — add more measurable achievements." if total_score >= 50 else
        "Needs restructuring and more content."
    )

    breakdown = {
        "contact": {"points": contact_score, "pct": round(contact_score / WEIGHTS["contact"], 2)},
        "summary": {"points": summary_score, "pct": round(summary_score / WEIGHTS["summary"], 2)},
        "skills": {"points": skills_score, "pct": round(skills_score / WEIGHTS["skills"], 2), "found": found_skills},
        "work": {"points": work_score, "pct": round(work_score / WEIGHTS["work"], 2)},
        "education": {"points": edu_score, "pct": round(edu_score / WEIGHTS["education"], 2)},
    }

    # --- Stricter missing sections logic ---
    missing_sections = []
    # Contact: only missing if BOTH email and phone are absent
    if not has_email and not has_phone:
        missing_sections.append("Contact Information")
    # Professional Summary: missing only if no header detected
    if not summary_header_present:
        missing_sections.append("Professional Summary")
    # Skills: missing only if no 'Skills' section header detected
    if not skills_header_present:
        missing_sections.append("Skills")
    # Work History: missing only if no 'Experience', 'Work History', etc. header detected
    if not work_header_present:
        missing_sections.append("Work History")
    # Education: missing only if no 'Education', 'Academic', etc. header detected
    if not edu_header_present:
        missing_sections.append("Education")

    return JSONResponse({
        "score": total_score,
        "label": label,
        "skills": found_skills,
        "keywords_found": [kw for kw in KEYWORDS if kw.lower() in text.lower()],
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "breakdown": breakdown,
        "overall_feedback": overall_feedback,
    })



# Gemini AI-powered resume analysis endpoint
@router.post("/analyze_ai/")
async def analyze_ai_resume(file: UploadFile = File(...), request: Request = None):

    if genai is None:
        raise HTTPException(status_code=500, detail="google-generativeai package not installed.")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY environment variable not set.")

    # Step 1: Extract and clean text
    text = clean_resume_text(await extract_text_from_pdf(file))

    # Step 2: Build prompt for Gemini
    prompt = (
        "Analyze the following resume and return a JSON object with these keys: "
        "score (0-100), label (Excellent/Good/Average/Weak), missing_sections (array), "
        "suggestions (array of objects with category and tips), overall_feedback (string). "
        "Resume:\n" + text
    )

    # Step 3: Call Gemini
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    content = response.text if hasattr(response, "text") else str(response)

    # Step 4: Parse JSON from Gemini response
    import json, re
    try:
        result = json.loads(content)
    except Exception:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        result = json.loads(match.group(0)) if match else {"error": "Could not parse Gemini response as JSON."}

    return JSONResponse(result)

# Utility endpoint to list available Gemini models
@router.get("/gemini_models/")
async def list_gemini_models():
    import os
    try:
        import google.generativeai as genai
    except ImportError:
        return JSONResponse({"error": "google-generativeai package not installed."}, status_code=500)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return JSONResponse({"error": "GEMINI_API_KEY environment variable not set."}, status_code=500)
    genai.configure(api_key=api_key)
    try:
        models = genai.list_models()
        # Filter for models that support 'generateContent' and are free (if possible)
        free_models = []
        for m in models:
            # Check supported methods and pricing info if available
            if hasattr(m, 'supported_generation_methods') and 'generateContent' in m.supported_generation_methods:
                # If model has 'pricing' or 'free' info, filter further (not always available)
                free_models.append({
                    "name": getattr(m, 'name', str(m)),
                    "methods": getattr(m, 'supported_generation_methods', []),
                })
        return JSONResponse({"models": free_models})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)