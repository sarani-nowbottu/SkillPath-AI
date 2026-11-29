"""
streamlit_app.py - Streamlit UI for SkillPath AI
Personalized Career Guidance & Intelligent Job Matching System
"""

import streamlit as st
import json
import os

from assessment_data import CAREER_PATHS, ALL_SKILLS_LIST
from recommendation_engine import analyze_skill_gaps, calculate_workload_feasibility
from ai_mentor import generate_mentor_reply

import job_database
import semantic_search
import job_matcher
import job_explainer
import evaluation

st.set_page_config(
    page_title="SkillPath AI - Career Guidance & Intelligent Job Matching",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1e293b;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #64748b;
        margin-bottom: 1.2rem;
    }
    .job-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .badge-green {
        background-color: #dcfce7;
        color: #166534;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-blue {
        background-color: #dbeafe;
        color: #1e40af;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-amber {
        background-color: #fef3c7;
        color: #92400e;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-red {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .metric-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🎓 SkillPath AI — Career Guidance & Intelligent Job Matching</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-Powered Career Roadmap • Semantic FAISS Job Discovery • Grounded Match Explanations • MCP Server</div>', unsafe_allow_html=True)

# Initialize Job Database Tables & Demo Data on start
job_database.init_job_tables()
job_database.seed_jobs_if_empty()

# Load candidate profile
active_student_id = "demo_student"
candidate_profile = job_database.get_candidate_profile(active_student_id)

# ==================== SIDEBAR USER INPUTS ====================
with st.sidebar:
    st.header("👤 Candidate Quick Profile")
    student_name = st.text_input("Candidate Name", value=candidate_profile.get("name", "Alex Chen"))
    education_level = st.selectbox(
        "Current Education",
        ["1st Year B.Tech / BCA", "2nd Year B.Tech / BCA", "3rd Year B.Tech / BCA", "4th Year / Final Year", "Graduate / Transitioner"],
        index=2
    )
    career_goal = st.selectbox(
        "Target Career Pathway",
        list(CAREER_PATHS.keys()),
        index=1 if "Python Developer" in CAREER_PATHS else 0
    )
    daily_hours = st.slider("Daily Study Time (Hours)", min_value=1.0, max_value=8.0, value=2.5, step=0.5)
    target_weeks = st.slider("Target Roadmap Duration (Weeks)", min_value=4, max_value=24, value=12, step=1)
    
    st.markdown("---")
    st.subheader("🛠️ Current Skills")
    default_skills = candidate_profile.get("current_skills") or ["Python", "Flask", "SQL", "Git", "REST APIs", "Docker"]
    extra_skills = [
        "Python", "Flask", "SQL", "Git", "REST APIs", "FastAPI", "Docker",
        "PyTorch", "Kubernetes", "LangChain", "MongoDB", "C++", "Prompt Engineering",
        "Scikit-Learn", "TensorFlow", "Pandas", "NumPy", "React", "Node.js", "PostgreSQL", "AWS", "FAISS"
    ]
    skill_options = list(dict.fromkeys(ALL_SKILLS_LIST + extra_skills + default_skills))
    existing_skills = st.multiselect(
        "Skills you currently possess:",
        options=skill_options,
        default=default_skills
    )
    
    generate_btn = st.button("🚀 Generate Roadmap", use_container_width=True)

# Fetch Career Metadata
career_info = CAREER_PATHS.get(career_goal, CAREER_PATHS["Full-Stack Developer"])
total_curriculum_hours = sum(s["duration_hours"] for s in career_info["stages"])

# ==================== MAIN TABS ====================
tab_match, tab_search, tab_roadmap, tab_quiz, tab_profile, tab_saved, tab_eval = st.tabs([
    "💼 Ranked Job Matches",
    "🔍 Semantic Job Search",
    "🗺️ Learning Roadmap",
    "📋 Diagnostic Assessment",
    "👤 Candidate Profile",
    "💾 Saved Jobs",
    "📊 Retrieval Evaluation"
])

# ============================================================
# TAB 1: RANKED JOB MATCHES (Hybrid 4-Part Scoring)
# ============================================================
with tab_match:
    st.subheader("🎯 Intelligent Ranked Job Matches")
    st.write(
        "Jobs ranked by our **transparent hybrid algorithm**: "
        "**Skill Match (40%) + Semantic Sim (35%) + Experience Fit (15%) + Preference Match (10%)**"
    )

    col_flt1, col_flt2, col_flt3 = st.columns(3)
    with col_flt1:
        cat_filter = st.selectbox("Filter Category", ["All Categories"] + job_database.JOB_CATEGORIES, key="match_cat")
    with col_flt2:
        loc_filter = st.selectbox("Filter Location", ["All Locations"] + job_database.POPULAR_LOCATIONS, key="match_loc")
    with col_flt3:
        type_filter = st.selectbox("Filter Job Type", ["All Types"] + job_database.JOB_TYPES, key="match_type")

    match_filters = {}
    if cat_filter != "All Categories":
        match_filters["category"] = cat_filter
    if loc_filter != "All Locations":
        match_filters["location"] = loc_filter
    if type_filter != "All Types":
        match_filters["job_type"] = type_filter

    current_profile_data = {
        "name": student_name,
        "current_skills": existing_skills,
        "target_roles": [career_goal, f"{career_goal} Intern"],
        "preferred_locations": candidate_profile.get("preferred_locations", ["Bangalore", "Remote"]),
        "experience_level": candidate_profile.get("experience_level", "Internship"),
        "career_interests": candidate_profile.get("career_interests", ""),
    }

    ranked_jobs = job_matcher.rank_jobs_for_candidate(current_profile_data, filters=match_filters, top_k=20)

    if not ranked_jobs:
        st.warning("No jobs matched your selected filters. Try broadening the filters above.")
    else:
        # Metrics banner
        mcol1, mcol2, mcol3, mcol4 = st.columns(4)
        mcol1.metric("Opportunities Found", len(ranked_jobs))
        mcol2.metric("Top Match Score", f"{ranked_jobs[0]['final_match_score']}%")
        avg_score = round(sum(j["final_match_score"] for j in ranked_jobs) / len(ranked_jobs), 1)
        mcol3.metric("Average Score", f"{avg_score}%")
        high_matches = sum(1 for j in ranked_jobs if j["final_match_score"] >= 70)
        mcol4.metric("High Matches (≥70%)", high_matches)

        st.markdown("---")

        for job in ranked_jobs:
            score = job["final_match_score"]
            badge_class = "badge-green" if score >= 80 else ("badge-blue" if score >= 60 else ("badge-amber" if score >= 40 else "badge-red"))
            is_saved = job_database.is_job_saved(active_student_id, job["id"])

            with st.container():
                c_top1, c_top2 = st.columns([4, 1])
                with c_top1:
                    st.markdown(f"### {job['title']} — <span style='color: #4f46e5;'>{job['company']}</span>", unsafe_allow_html=True)
                    st.markdown(f"📍 **{job['location']}** ({job['job_type']}) • 🏷️ **{job['category']}** • 💼 **{job['experience_level']}**")
                with c_top2:
                    st.markdown(f"<div style='text-align: right;'><span class='{badge_class}' style='font-size: 1.1rem; padding: 6px 12px;'>{score:.1f}% Match</span><br><small style='color: #64748b;'>{job['match_level']}</small></div>", unsafe_allow_html=True)

                # 4-Component Score Breakdown
                b1, b2, b3, b4 = st.columns(4)
                b1.caption(f"🛠️ **Skill Match**: {job['skill_score']}% (wt: 40%)")
                b2.caption(f"🧠 **Semantic Sim**: {job['semantic_similarity']}% (wt: 35%)")
                b3.caption(f"📈 **Experience Fit**: {job['experience_fit']}% (wt: 15%)")
                b4.caption(f"📌 **Preference Match**: {job['preference_match']}% (wt: 10%)")

                # Skills Comparison Pills
                s_col1, s_col2 = st.columns(2)
                with s_col1:
                    matched_str = ", ".join(job["matching_skills"]) if job["matching_skills"] else "None"
                    st.markdown(f"✅ **Matching Skills**: <span class='badge-green'>{matched_str}</span>", unsafe_allow_html=True)
                with s_col2:
                    missing_req_str = ", ".join(job["missing_required"]) if job["missing_required"] else "None (All Required Matched!)"
                    st.markdown(f"❌ **Missing Required**: <span class='badge-red'>{missing_req_str}</span>", unsafe_allow_html=True)

                if job.get("missing_preferred"):
                    st.caption(f"⚠️ **Missing Preferred**: {', '.join(job['missing_preferred'])}")

                # Grounded AI Explanation Expander
                with st.expander("🤖 View Grounded AI Match Analysis & Recommendations"):
                    explanation = job_explainer.explain_job_match(current_profile_data, job)
                    st.markdown(f"**Fit Summary**: {explanation.match_summary}")
                    st.info(f"**Verdict**: {explanation.fit_verdict}")
                    st.markdown(f"**Recommended Skills to Learn**: `{'`, `'.join(explanation.recommended_skills)}`")
                    st.markdown(f"**Actionable Learning Plan**: {explanation.learning_suggestions}")

                # Action Buttons
                btn_col1, btn_col2, btn_col3 = st.columns([1, 1.5, 2])
                with btn_col1:
                    save_label = "★ Saved" if is_saved else "☆ Save Job"
                    if st.button(save_label, key=f"save_btn_{job['id']}"):
                        job_database.toggle_save_job(active_student_id, job["id"])
                        st.rerun()
                with btn_col2:
                    if st.button("🗺️ Create Roadmap for Missing", key=f"road_btn_{job['id']}"):
                        st.session_state["target_job_missing"] = job["missing_required"] + job["missing_preferred"]
                        st.session_state["target_job_title"] = job["title"]
                        st.success(f"Roadmap target set for {job['title']}! Switch to the Learning Roadmap tab.")
                with btn_col3:
                    if job.get("application_url"):
                        st.markdown(f"[🔗 Apply via Job Portal]({job['application_url']}) *(Sample Demo Link)*")

                st.markdown("<hr style='border: 0.5px solid #e2e8f0; margin: 1rem 0;'>", unsafe_allow_html=True)


# ============================================================
# TAB 2: SEMANTIC JOB SEARCH (Sentence Transformers + FAISS)
# ============================================================
with tab_search:
    st.subheader("🔍 Semantic Natural Language Job Search")
    st.write(
        "Search through 130+ tech internships using **Sentence Transformers (`all-MiniLM-L6-v2`)** and **FAISS vector similarity**. "
        "Retrieval is powered by semantic meaning, not just exact keywords."
    )

    query_input = st.text_input(
        "Enter your search query (natural language or skills):",
        value="AI internships where I can build intelligent applications using Python and LLMs",
        placeholder="e.g., Python backend APIs and Docker, Data analyst SQL PowerBI, Cloud Kubernetes..."
    )

    sq_col1, sq_col2, sq_col3 = st.columns(3)
    with sq_col1:
        s_cat = st.selectbox("Category Filter", ["All Categories"] + job_database.JOB_CATEGORIES, key="sem_cat")
    with sq_col2:
        s_loc = st.selectbox("Location Filter", ["All Locations"] + job_database.POPULAR_LOCATIONS, key="sem_loc")
    with sq_col3:
        s_type = st.selectbox("Job Type Filter", ["All Types"] + job_database.JOB_TYPES, key="sem_type")

    sem_filters = {}
    if s_cat != "All Categories":
        sem_filters["category"] = s_cat
    if s_loc != "All Locations":
        sem_filters["location"] = s_loc
    if s_type != "All Types":
        sem_filters["job_type"] = s_type

    if st.button("🔍 Search with FAISS Vector Engine", use_container_width=True) or query_input:
        with st.spinner("Searching FAISS vector index..."):
            search_results = semantic_search.search_jobs_semantic(query_input, top_k=15, filters=sem_filters)

        st.markdown(f"**Found {len(search_results)} relevant listings** for query: *'{query_input}'*")
        for res in search_results:
            sim = res.get("semantic_similarity", 0.0)
            badge_class = "badge-green" if sim >= 65 else ("badge-blue" if sim >= 50 else "badge-amber")

            with st.container():
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown(f"#### {res['title']} — <span style='color: #4f46e5;'>{res['company']}</span>", unsafe_allow_html=True)
                    st.caption(f"📍 {res['location']} ({res['job_type']}) • 🏷️ {res['category']} • 💼 {res['experience_level']}")
                with c2:
                    st.markdown(f"<div style='text-align: right;'><span class='{badge_class}' style='font-size: 1rem; padding: 4px 10px;'>{sim:.1f}% Similarity</span></div>", unsafe_allow_html=True)

                st.write(res["description"])
                st.markdown(f"**Required Skills**: `{'`, `'.join(res.get('required_skills', []))}`")
                if res.get("preferred_skills"):
                    st.caption(f"**Preferred Skills**: {', '.join(res.get('preferred_skills', []))}")
                st.markdown("<hr style='border: 0.5px solid #f1f5f9; margin: 0.8rem 0;'>", unsafe_allow_html=True)


# ============================================================
# TAB 3: GENERATED LEARNING ROADMAP (Existing Enhanced)
# ============================================================
with tab_roadmap:
    if "target_job_missing" in st.session_state:
        st.info(f"🎯 **Target Job**: Focusing roadmap for **{st.session_state.get('target_job_title')}**! Missing skills to master: `{', '.join(st.session_state['target_job_missing'])}`")

    st.subheader(f"🗺️ Step-by-Step Learning Roadmap: {career_goal}")
    feasibility = calculate_workload_feasibility(total_curriculum_hours, daily_hours, target_weeks)

    r_col1, r_col2, r_col3, r_col4 = st.columns(4)
    r_col1.metric("Curriculum Hours", f"{total_curriculum_hours}h")
    r_col2.metric("Pacing", f"{daily_hours}h / day")
    r_col3.metric("Estimated Timeline", f"{feasibility['needed_weeks']} Weeks", delta=f"{target_weeks - feasibility['needed_weeks']}w margin")
    r_col4.metric("Feasibility", feasibility["status"])

    st.info(f"💡 **Pacing Insight**: {feasibility['note']}")

    # Stages display
    for stage in career_info["stages"]:
        with st.expander(f"📌 Stage {stage['order']}: {stage['title']} (~{stage['duration_hours']} Hours)", expanded=(stage['order'] == 1)):
            st.write(f"*{stage['description']}*")
            colA, colB = st.columns([1, 1])
            with colA:
                st.markdown("**Learning Topics Checklist:**")
                for top in stage["topics"]:
                    st.checkbox(f"Master: {top}", key=f"road_chk_{stage['order']}_{top}")
                st.markdown("**Verified Free Resources:**")
                for r in stage["resources"]:
                    st.markdown(f"- [{r['title']}]({r['url']})")
            with colB:
                st.markdown("**🛠️ Hands-on Mini-Project:**")
                mp = stage["mini_project"]
                st.info(f"**{mp['title']}** ({mp['difficulty']})\n\n"
                        f"**Problem**: {mp['problem']}\n\n"
                        f"**Skills Practiced**: {mp['skills']}\n\n"
                        f"**Completion Criteria**: {mp['completion_criteria']}")

    # AI Mentor Section
    st.markdown("---")
    st.subheader("🤖 AI Career Mentor Strategic Advice")
    mentor_context = {
        "name": student_name,
        "career_goal": career_goal,
        "active_stage_title": career_info["stages"][0]["title"],
        "overall_progress": 25
    }
    advice = generate_mentor_reply("How should I prepare for internships in this domain?", mentor_context)
    st.markdown(advice["content"])


# ============================================================
# TAB 4: DIAGNOSTIC ASSESSMENT
# ============================================================
with tab_quiz:
    st.subheader(f"📋 Diagnostic Assessment: {career_goal}")
    st.write("Answer foundational questions to benchmark your baseline readiness:")

    quiz_answers = {}
    for idx, q in enumerate(career_info["quiz"]):
        st.markdown(f"**Q{idx+1}. {q['question']}** *(Category: {q['category']})*")
        quiz_answers[q["id"]] = st.radio(
            f"Select answer for Q{idx+1}:",
            options=q["options"],
            key=f"tab_quiz_{q['id']}",
            label_visibility="collapsed"
        )
        st.markdown("<br>", unsafe_allow_html=True)

    if st.button("Submit Assessment & Benchmark Skills"):
        score = sum(1 for q in career_info["quiz"] if quiz_answers.get(q["id"]) == q["options"][q["correct_index"]])
        total = len(career_info["quiz"])
        pct = round((score / total) * 100)
        st.success(f"Assessment Complete! Your Score: **{score}/{total} ({pct}%)**")


# ============================================================
# TAB 5: CANDIDATE CAREER PROFILE (SQLite Persistence)
# ============================================================
with tab_profile:
    st.subheader("👤 Candidate Profile Management")
    st.write("Update your career profile. This profile is stored in SQLite and powers personalized job ranking and semantic matching.")

    with st.form("candidate_profile_form"):
        pf_name = st.text_input("Full Name", value=candidate_profile.get("name", "Alex Chen"))
        pf_edu = st.text_input("Education", value=candidate_profile.get("education", "B.Tech in Computer Science (3rd Year)"))
        pf_exp = st.selectbox(
            "Experience Level",
            ["Internship", "Entry-Level", "Junior", "Mid-Level"],
            index=0 if candidate_profile.get("experience_level") == "Internship" else 1
        )
        
        pf_skills_str = st.text_area(
            "Current Skills (comma-separated)",
            value=", ".join(candidate_profile.get("current_skills", ["Python", "Flask", "SQL", "Git", "REST APIs", "Docker"]))
        )
        
        pf_roles_str = st.text_area(
            "Target Roles (comma-separated)",
            value=", ".join(candidate_profile.get("target_roles", ["Python Developer Intern", "Backend Developer Intern", "AI/ML Intern"]))
        )

        pf_loc_str = st.text_input(
            "Preferred Locations (comma-separated)",
            value=", ".join(candidate_profile.get("preferred_locations", ["Bangalore", "Hyderabad", "Remote"]))
        )

        pf_interests = st.text_area(
            "Career Interests & Goals",
            value=candidate_profile.get("career_interests", "Building scalable backend services and intelligent AI/ML applications")
        )

        save_pf_btn = st.form_submit_button("💾 Save Profile to SQLite")
        if save_pf_btn:
            new_profile = {
                "name": pf_name,
                "education": pf_edu,
                "experience_level": pf_exp,
                "current_skills": [s.strip() for s in pf_skills_str.split(",") if s.strip()],
                "target_roles": [r.strip() for r in pf_roles_str.split(",") if r.strip()],
                "preferred_locations": [l.strip() for l in pf_loc_str.split(",") if l.strip()],
                "preferred_job_types": ["Remote", "Hybrid"],
                "career_interests": pf_interests,
                "preferred_technologies": ["Python", "FastAPI", "SQLite", "PyTorch"],
                "skills_to_learn": ["Kubernetes", "Vector Databases"]
            }
            job_database.save_candidate_profile(active_student_id, new_profile)
            st.success("Candidate Profile updated successfully in SQLite database!")
            st.rerun()


# ============================================================
# TAB 6: SAVED JOBS
# ============================================================
with tab_saved:
    st.subheader("💾 Saved Bookmarked Jobs")
    saved_list = job_database.get_saved_jobs(active_student_id)

    if not saved_list:
        st.info("You haven't saved any jobs yet. Browse the 'Ranked Job Matches' tab and click '☆ Save Job' on any listing to bookmark it here!")
    else:
        st.write(f"You have **{len(saved_list)} bookmarked jobs**:")
        for sj in saved_list:
            with st.container():
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown(f"#### {sj['title']} — <span style='color: #4f46e5;'>{sj['company']}</span>", unsafe_allow_html=True)
                    st.caption(f"📍 {sj['location']} ({sj['job_type']}) • 🏷️ {sj['category']} • Saved on: {sj.get('saved_at', 'Recently')}")
                    st.markdown(f"**Required Skills**: `{'`, `'.join(sj.get('required_skills', []))}`")
                with c2:
                    if st.button("🗑️ Remove", key=f"unsave_{sj['id']}"):
                        job_database.toggle_save_job(active_student_id, sj["id"])
                        st.rerun()
                st.markdown("<hr style='border: 0.5px solid #f1f5f9; margin: 0.8rem 0;'>", unsafe_allow_html=True)


# ============================================================
# TAB 7: RETRIEVAL & MATCHING EVALUATION BENCHMARK
# ============================================================
with tab_eval:
    st.subheader("📊 Retrieval & Ranking Evaluation Benchmark")
    st.write(
        "Quantitative evaluation of the semantic retrieval system across **10 standard benchmark queries** "
        "measuring **Precision@5**, **Recall@5**, and **Mean Reciprocal Rank (MRR)**."
    )

    if st.button("▶️ Run Evaluation Benchmark Now"):
        with st.spinner("Evaluating retrieval pipeline across benchmark test cases..."):
            eval_metrics = evaluation.run_evaluation(k=5)
            st.session_state["eval_metrics"] = eval_metrics

    metrics_data = st.session_state.get("eval_metrics")
    if metrics_data:
        ev1, ev2, ev3 = st.columns(3)
        ev1.metric("Mean Precision@5", f"{metrics_data['mean_precision_at_k'] * 100:.1f}%", help="Proportion of top-5 retrieved jobs that are relevant.")
        ev2.metric("Mean Recall@5", f"{metrics_data['mean_recall_at_k'] * 100:.1f}%", help="Proportion of total relevant jobs retrieved in top-5.")
        ev3.metric("Mean Reciprocal Rank (MRR)", f"{metrics_data['mean_mrr']:.3f}", help="1.000 means the #1 retrieved job is always relevant.")

        st.markdown("---")
        st.subheader("Per-Query Retrieval Breakdown")
        
        table_rows = []
        for d in metrics_data["details"]:
            table_rows.append({
                "Test ID": d["test_id"],
                "Query Name": d["name"],
                "Target Category": d["target_category"],
                "P@5": f"{d['precision_at_k'] * 100:.0f}%",
                "R@5": f"{d['recall_at_k'] * 100:.0f}%",
                "MRR": d["reciprocal_rank"],
                "Top Retrieved Job": d["top_job_title"],
                "Similarity": f"{d['top_job_sim']}%"
            })
        st.table(table_rows)
    else:
        st.info("Click **'▶️ Run Evaluation Benchmark Now'** to execute the live evaluation suite.")
