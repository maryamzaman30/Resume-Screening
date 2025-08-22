import streamlit as st
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import os

# Local utilities
from utils.file_processor import process_uploaded_file
from utils.similarity_calculator import calculate_similarities, find_top_matches
from utils.skill_extractor import extract_skills, highlight_matching_skills

# -----------------------------
# Cache Models & Data
# -----------------------------
@st.cache_resource
def load_embedding_model():
    """Load and cache the sentence transformer model."""
    return SentenceTransformer("all-MiniLM-L6-v2")


@st.cache_data
def load_preprocessed_data(_cache_bump: int = 0):
    """Load cleaned resumes, jobs, and precomputed embeddings."""
    resumes = pd.read_csv("dataset/cleaned/processed_resumes.csv")
    jobs = pd.read_csv("dataset/cleaned/processed_jobs.csv")
    resume_embeddings = np.load("dataset/embeddings/resume_embeddings.npy")
    job_embeddings = np.load("dataset/embeddings/job_embeddings.npy")

    # Sanity check for cleaned text
    if "text" not in jobs.columns:
        raise ValueError("Processed jobs file is missing 'text' column")

    return resumes, jobs, resume_embeddings, job_embeddings


def get_cache_bump():
    """Use file modification times to auto-bust cache when data updates."""
    def mt(path):
        return int(os.path.getmtime(path)) if os.path.exists(path) else 0

    return sum([
        mt("dataset/cleaned/processed_resumes.csv"),
        mt("dataset/cleaned/processed_jobs.csv"),
        mt("dataset/embeddings/resume_embeddings.npy"),
        mt("dataset/embeddings/job_embeddings.npy"),
    ])


# -----------------------------
# Main App
# -----------------------------
def main():
    st.set_page_config(page_title="Resume Screening System", page_icon="📄", layout="wide")

    st.title("📄 Resume Screening System")
    st.markdown("Upload your resume to find matching job opportunities using AI-powered NLP analysis.")

    # Session state
    if "uploaded_resume_text" not in st.session_state:
        st.session_state.uploaded_resume_text = None
    if "analysis_results" not in st.session_state:
        st.session_state.analysis_results = None

    # Reload button to clear caches
    if st.button("♻️ Reload Data"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.rerun()

    # Load preprocessed datasets
    with st.spinner("Loading datasets and AI models..."):
        model = load_embedding_model()
        try:
            resumes, jobs, resume_embeddings, job_embeddings = load_preprocessed_data(get_cache_bump())
        except Exception as e:
            st.error(f"❌ Failed to load preprocessed data: {e}")
            return

    st.success(f"✅ Loaded {len(resumes)} resumes and {len(jobs)} job descriptions")

    # -----------------------------
    # Upload Resume
    # -----------------------------
    st.header("Upload Your Resume")
    uploaded_file = st.file_uploader(
        "Choose a resume file",
        type=["txt", "pdf", "docx"],
        help="Supported formats: .txt, .pdf, .docx"
    )

    if uploaded_file:
        with st.spinner("Processing uploaded resume..."):
            resume_text = process_uploaded_file(uploaded_file)

        if resume_text:
            st.session_state.uploaded_resume_text = resume_text
            st.success("✅ Resume uploaded and processed successfully!")

            with st.expander("Preview Extracted Text"):
                preview = resume_text[:1000] + "..." if len(resume_text) > 1000 else resume_text
                st.text_area("Resume Content", preview, height=200, disabled=True)
        else:
            st.error("❌ Failed to extract text from the uploaded file.")
            return

    # -----------------------------
    # Job Matching Analysis
    # -----------------------------
    if st.session_state.uploaded_resume_text:
        st.header("Job Matching Analysis")

        if st.button("🔍 Find Matching Jobs", type="primary"):
            with st.spinner("Analyzing resume and finding matches..."):
                # Encode uploaded resume
                resume_embedding = model.encode([st.session_state.uploaded_resume_text])

                # Similarities with precomputed job embeddings
                similarities = calculate_similarities(resume_embedding, job_embeddings)

                # Top matches
                top_matches = find_top_matches(similarities, jobs.to_dict(orient="records"), top_k=10)

                # Extract skills
                resume_skills = extract_skills(st.session_state.uploaded_resume_text)

                st.session_state.analysis_results = {
                    "matches": top_matches,
                    "resume_skills": resume_skills,
                }

        # -----------------------------
        # Results Display
        # -----------------------------
        if st.session_state.analysis_results:
            results = st.session_state.analysis_results

            st.header("🎯 Top Job Matches")

            # Skills + Stats
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📋 Extracted Skills from Your Resume")
                if results["resume_skills"]:
                    skills_text = ", ".join(results["resume_skills"][:15])
                    st.info(f"**Key Skills:** {skills_text}")
                else:
                    st.warning("No specific skills extracted.")

            with col2:
                st.subheader("📊 Match Statistics")
                matches = results["matches"]
                if matches:
                    avg_score = np.mean([m["similarity"] for m in matches])
                    st.metric("Average Match Score", f"{avg_score:.1%}")
                    st.metric("Best Match Score", f"{matches[0]['similarity']:.1%}")

            # Individual Matches
            st.subheader("🔥 Best Matching Positions")
            for i, match in enumerate(results["matches"][:5], 1):
                with st.expander(f"#{i} {match['title']} - {match['similarity']:.1%} Match", expanded=i == 1):
                    col1, col2 = st.columns([2, 1])

                    with col1:
                        st.write(f"**Company:** {match['company']}")
                        st.write(f"**Match Score:** {match['similarity']:.1%}")

                        # Always show cleaned text (fallback to original if missing)
                        job_desc = str(match.get("text") or match.get("original", ""))
                        job_desc = " ".join(job_desc.split())
                        job_desc = job_desc.replace(". ", ".\n\n")

                        st.write("**Job Description:**")
                        st.markdown(
                            f"""
                            <div style="max-height:500px; overflow-y:auto; padding:15px; line-height:1.6; white-space:pre-line; text-align:left;">
                                {job_desc}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    with col2:
                        job_skills = extract_skills(match.get("text", ""))
                        matching_skills = highlight_matching_skills(results["resume_skills"], job_skills)

                        if matching_skills:
                            st.write("**🎯 Matching Skills:**")
                            for skill in matching_skills[:8]:
                                st.success(f"✓ {skill}")

                        st.write("**💡 Why This Matches:**")
                        if match["similarity"] > 0.7:
                            st.write("• Excellent skill alignment  \n• Strong experience match")
                        elif match["similarity"] > 0.5:
                            st.write("• Good skill overlap  \n• Relevant experience")
                        else:
                            st.write("• Some transferable skills  \n• Entry-level opportunity")

            # Other matches
            if len(results["matches"]) > 5:
                st.subheader("📋 Other Potential Matches")
                for match in results["matches"][5:]:
                    col1, col2, col3 = st.columns([3, 2, 1])
                    with col1:
                        st.write(f"**{match['title']}**")
                    with col2:
                        st.write(f"{match['company']}")
                    with col3:
                        st.write(f"{match['similarity']:.1%}")

    # Footer
    st.markdown("---")
    st.markdown("💡 **Tip:** For better matches, ensure your resume includes relevant keywords and skills for your target positions.")


if __name__ == "__main__":
    main()
