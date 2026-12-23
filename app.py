import streamlit as st
from analyzer import analyze_skill_gap
from database import init_db, save_analysis, get_recent_analyses

st.set_page_config(
    page_title="Skill Gap Analyser",
    page_icon="🎯",
    layout="wide",
)

# Initialize PostgreSQL table if DATABASE_URL is set
db_connected = init_db()

st.title("🎯 Skill Gap Analyser")
st.caption(
    "Benchmark your skills and resume text against any job description using TF-IDF & Cosine Similarity."
)

col1, col2 = st.columns(2)

with col1:
    role_title = st.text_input("Target Role Title", placeholder="e.g., AI / ML Intern")
    user_text = st.text_area(
        "Your Skills / Resume Text",
        height=240,
        placeholder="Paste your skills, projects, or resume summary here...\nExample: Python, Scikit-learn, PostgreSQL, SQL, Git, Pandas, Machine Learning, HTML, CSS",
    )

with col2:
    job_description = st.text_area(
        "Job Description",
        height=305,
        placeholder="Paste the job description or required qualifications here...",
    )

if st.button("Analyze Skill Gap", type="primary", use_container_width=True):
    if not user_text.strip() or not job_description.strip():
        st.warning("Please fill in both your skills/resume text and the job description.")
    else:
        result = analyze_skill_gap(user_text, job_description)

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("TF-IDF Similarity Score", f"{result['match_score']}%")
        m2.metric("Required Skill Coverage", f"{result['skill_coverage']}%")
        m3.metric("Missing Skills Count", len(result["missing_skills"]))

        st.progress(min(int(result["skill_coverage"]), 100))

        c_match, c_miss, c_extra = st.columns(3)
        with c_match:
            st.subheader("✅ Matched Skills")
            if result["matched_skills"]:
                for s in result["matched_skills"]:
                    st.markdown(f"- `{s}`")
            else:
                st.caption("No direct keyword matches found.")

        with c_miss:
            st.subheader("⚠️ Missing Skills (To Learn)")
            if result["missing_skills"]:
                for s in result["missing_skills"]:
                    st.markdown(f"- `{s}`")
            else:
                st.caption("No missing skills detected from the keyword list!")

        with c_extra:
            st.subheader("💡 Extra Strengths")
            if result["extra_skills"]:
                for s in result["extra_skills"]:
                    st.markdown(f"- `{s}`")
            else:
                st.caption("None outside the job description.")

        if db_connected:
            save_analysis(role_title, result)
            st.success("Analysis saved to PostgreSQL!")
        else:
            st.info(
                "Running without PostgreSQL persistence (set `DATABASE_URL` in `.env` to save history)."
            )

# Show history if PostgreSQL is connected
if db_connected:
    st.divider()
    st.subheader("🕒 Recent Analyses (PostgreSQL History)")
    history = get_recent_analyses(10)
    if history:
        st.dataframe(history, use_container_width=True)
    else:
        st.caption("No saved analyses yet. Run your first scan above!")
