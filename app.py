import streamlit as st
import os
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader

# Load env
load_dotenv()

# Page config
st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

# Title
st.markdown("""
    <h1 style='text-align: center;'>📄 AI Resume Analyzer</h1>
    <p style='text-align: center;'>Analyze your resume against job descriptions using AI</p>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    st.write("Upload your resume and paste a job description to analyze match score.")

# Upload resume
uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")

# JD input
jd = st.text_area("Paste Job Description")

# Initialize LLM
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.1-8b-instant"
)

# Extract text from PDF
def extract_resume_text(file):
    with open("resume.pdf", "wb") as f:
        f.write(file.read())
    loader = PyPDFLoader("resume.pdf")
    docs = loader.load()
    text = ""
    for d in docs:
        text += d.page_content
    return text

# Parse LLM response
def parse_response(response):
    score_match = re.search(r'(\d+)%', response)
    score = int(score_match.group(1)) if score_match else 0

    strong = re.findall(r'- (.*)', response.split("Strong Points:")[-1].split("Missing Skills:")[0])
    missing = re.findall(r'- (.*)', response.split("Missing Skills:")[-1].split("Suggestions:")[0])
    suggestions = re.findall(r'- (.*)', response.split("Suggestions:")[-1])

    return score, strong, missing, suggestions

# Main logic
if uploaded_file and jd:

    resume_text = extract_resume_text(uploaded_file)

    if st.button("🔍 Analyze Resume"):

        with st.spinner("Analyzing..."):

            prompt = f"""
            You are an AI Resume Analyzer.

            Resume:
            {resume_text}

            Job Description:
            {jd}

            Give output in this EXACT format:

            Match Score: XX%

            Strong Points:
            - point 1
            - point 2

            Missing Skills:
            - skill 1
            - skill 2

            Suggestions:
            - suggestion 1
            - suggestion 2
            """

            response = llm.invoke(prompt).content

            score, strong_points, missing_skills, suggestions = parse_response(response)

        # UI Output
        st.subheader("📊 Analysis Result")

        # Score
        st.markdown("### 🎯 Match Score")
        st.progress(score / 100)
        st.success(f"{score}% Match")

        # Strong Points
        st.markdown("### 💪 Strong Points")
        if strong_points:
            for point in strong_points:
                st.success(f"✅ {point}")
        else:
            st.info("No strong points identified")

        # Missing Skills
        st.markdown("### ⚠️ Missing Skills")
        if missing_skills:
            for skill in missing_skills:
                st.warning(f"❌ {skill}")
        else:
            st.success("No major missing skills!")

        # Suggestions
        st.markdown("### 🚀 Suggestions")
        if suggestions:
            for s in suggestions:
                st.info(f"👉 {s}")
        else:
            st.success("Your resume is strong!")

        # Resume improvement (JD-aware)
        if st.button("✨ Improve Resume"):
            improved = llm.invoke(f"""
            You are an expert resume reviewer.

            Improve this resume based on the job description.

            Resume:
            {resume_text}

            Job Description:
            {jd}

            Give:
            - Improved bullet points
            - Better wording
            - Strong action verbs
            - Quantified achievements
            """)
            st.subheader("📄 Improved Resume Suggestions")
            st.write(improved.content)

else:
    st.info("Please upload a resume and paste a job description.")