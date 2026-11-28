"""
Unit and Integration Tests for SkillPath AI Job Discovery & Matching System.
Validates SQLite job storage, hybrid ranking formula, semantic FAISS retrieval,
Pydantic explanation validation, evaluation metrics, and MCP server tools.
"""

import pytest
import os
import json

import job_database
import semantic_search
import job_matcher
import job_explainer
import evaluation
import mcp_server


@pytest.fixture(scope="module")
def sample_candidate_profile():
    return {
        "student_id": "test_student_pytest",
        "name": "Jordan Lee",
        "current_skills": ["Python", "Flask", "SQL", "Git", "REST APIs", "Docker"],
        "target_roles": ["Python Developer Intern", "Backend Developer Intern"],
        "preferred_locations": ["Bangalore", "Remote"],
        "preferred_job_types": ["Remote", "Hybrid"],
        "experience_level": "Internship",
        "education": "3rd Year B.Tech",
        "career_interests": "Scalable web backends and microservices",
        "preferred_technologies": ["Python", "FastAPI", "PostgreSQL"],
        "skills_to_learn": ["FastAPI", "Kubernetes"]
    }


# ==================== DATABASE TESTS ====================

def test_job_database_seeding():
    """Verify that job tables exist and at least 100 sample jobs are seeded idempotently."""
    job_database.init_job_tables()
    initial_count = job_database.seed_jobs_if_empty()
    assert initial_count >= 100

    # Test idempotency (calling again should not duplicate rows)
    second_count = job_database.seed_jobs_if_empty()
    assert second_count == initial_count


def test_job_query_and_filters():
    """Verify filtering jobs by category and location in SQLite."""
    all_jobs = job_database.get_all_jobs()
    assert len(all_jobs) >= 100

    # Filter by category
    py_jobs = job_database.get_all_jobs({"category": "Python Developer Intern"})
    assert len(py_jobs) > 0
    for j in py_jobs:
        assert j["category"] == "Python Developer Intern"


def test_candidate_profile_persistence(sample_candidate_profile):
    """Verify saving and retrieving candidate profile from SQLite."""
    student_id = "test_persistence_student"
    sample_candidate_profile["student_id"] = student_id

    success = job_database.save_candidate_profile(student_id, sample_candidate_profile)
    assert success is True

    loaded = job_database.get_candidate_profile(student_id)
    assert loaded is not None
    # name is not stored as a DB column; verify skill lists persist correctly
    assert "Python" in loaded["current_skills"]
    assert "Bangalore" in loaded["preferred_locations"]
    assert loaded["experience_level"] == "Internship"


def test_job_bookmarking():
    """Verify saving and unsaving jobs in SQLite."""
    student_id = "test_student_saved"
    all_jobs = job_database.get_all_jobs()
    job_to_save = all_jobs[0]["id"]

    # Save
    result = job_database.toggle_save_job(student_id, job_to_save)
    # toggle_save_job returns a dict with 'saved' key or a bool
    is_saved = result if isinstance(result, bool) else result.get("saved", False)
    assert is_saved is True
    assert job_database.is_job_saved(student_id, job_to_save) is True

    saved_list = job_database.get_saved_jobs(student_id)
    assert any(j["id"] == job_to_save for j in saved_list)

    # Unsave
    result2 = job_database.toggle_save_job(student_id, job_to_save)
    is_saved2 = result2 if isinstance(result2, bool) else result2.get("saved", True)
    assert is_saved2 is False
    assert job_database.is_job_saved(student_id, job_to_save) is False


# ==================== HYBRID RANKING TESTS ====================

def test_deterministic_scoring_formula(sample_candidate_profile):
    """
    Verify that the final score strictly obeys the 4-part formula:
    Final Score = (Skill * 0.40) + (Semantic * 0.35) + (Experience * 0.15) + (Preference * 0.10)
    """
    sample_job = {
        "id": 999,
        "title": "Python Backend Intern",
        "company": "Tech Corp",
        "category": "Python Developer Intern",
        "location": "Bangalore",
        "job_type": "Hybrid",
        "experience_level": "Internship",
        "required_skills": ["Python", "Flask", "SQL"],
        "preferred_skills": ["Docker", "Kubernetes"],
        "description": "Backend engineering with Python and Flask."
    }

    scored = job_matcher.score_and_match_job(sample_candidate_profile, sample_job, precomputed_semantic_sim=80.0)

    skill_score = scored["skill_score"]
    sem_score = scored["semantic_similarity"]
    exp_fit = scored["experience_fit"]
    pref_match = scored["preference_match"]

    expected_score = round(
        (skill_score * 0.40) + (sem_score * 0.35) + (exp_fit * 0.15) + (pref_match * 0.10),
        1
    )
    assert scored["final_match_score"] == expected_score
    assert 0.0 <= scored["final_match_score"] <= 100.0


def test_skill_breakdown_logic():
    """Verify accurate detection of matching vs missing required & preferred skills."""
    candidate_skills = ["Python", "Git", "SQL"]
    sample_job = {
        "required_skills": ["Python", "Django", "SQL"],
        "preferred_skills": ["Docker", "Git"]
    }

    breakdown = job_matcher.compute_skill_breakdown(candidate_skills, sample_job)
    assert "Python" in breakdown["matching_skills"]
    assert "SQL" in breakdown["matching_skills"]
    assert "Git" in breakdown["matching_skills"]
    assert "Django" in breakdown["missing_required"]
    assert "Docker" in breakdown["missing_preferred"]


def test_experience_fit_computation():
    """Verify experience hierarchy fit score."""
    # Exact match
    assert job_matcher.compute_experience_fit("Internship", "Internship") == 100.0
    # Entry-level candidate applying to internship
    assert job_matcher.compute_experience_fit("Entry-level", "Internship") == 90.0
    # Internship candidate applying to entry-level
    assert job_matcher.compute_experience_fit("Internship", "Entry-level") == 80.0


def test_rank_jobs_descending_order(sample_candidate_profile):
    """Verify that rank_jobs_for_candidate returns jobs sorted by final_match_score descending."""
    ranked = job_matcher.rank_jobs_for_candidate(sample_candidate_profile, top_k=5)
    assert len(ranked) > 0
    for i in range(len(ranked) - 1):
        assert ranked[i]["final_match_score"] >= ranked[i + 1]["final_match_score"]


# ==================== SEMANTIC SEARCH & FALLBACK TESTS ====================

def test_semantic_search_retrieval():
    """Verify semantic search retrieves relevant results with cosine similarity scores."""
    results = semantic_search.search_jobs_semantic("Python backend developer APIs", top_k=5)
    assert len(results) > 0
    top_result = results[0]
    assert "semantic_similarity" in top_result
    assert 0.0 <= top_result["semantic_similarity"] <= 100.0


def test_tfidf_fallback_execution():
    """Verify that TF-IDF fallback functions correctly and scores jobs."""
    all_jobs = job_database.get_all_jobs()[:10]
    fallback_res = semantic_search.tfidf_search_fallback("Python Flask SQL", all_jobs, top_k=3)
    assert len(fallback_res) > 0
    assert fallback_res[0][1] >= 0.0


# ==================== PYDANTIC EXPLANATION TESTS ====================

def test_pydantic_explanation_schema(sample_candidate_profile):
    """Verify that JobMatchExplanation validates schema structure and types."""
    sample_job = job_database.get_all_jobs()[0]
    scored = job_matcher.score_and_match_job(sample_candidate_profile, sample_job)

    explanation = job_explainer.explain_job_match(sample_candidate_profile, scored)
    assert isinstance(explanation, job_explainer.JobMatchExplanation)
    assert len(explanation.match_summary) > 0
    assert len(explanation.fit_verdict) > 0
    assert isinstance(explanation.matching_skills, list)
    assert isinstance(explanation.missing_skills, list)
    assert isinstance(explanation.recommended_skills, list)


# ==================== MCP SERVER TOOLS TESTS ====================

def test_mcp_job_tools():
    """Verify that the 5 new job MCP tools execute without error."""
    # 1. search_jobs
    res = mcp_server.handle_call_tool("search_jobs", {"query": "AI and Python", "top_k": 3})
    assert "jobs" in res
    assert len(res["jobs"]) > 0

    # 2. get_job_details
    detail = mcp_server.handle_call_tool("get_job_details", {"job_id": 1})
    assert "job" in detail
    assert detail["job"]["id"] == 1

    # 3. calculate_job_match
    match_res = mcp_server.handle_call_tool("calculate_job_match", {"job_id": 1})
    assert "final_match_score" in match_res
    assert "score_breakdown" in match_res

    # 4. get_recommended_jobs
    rec_res = mcp_server.handle_call_tool("get_recommended_jobs", {"top_k": 3})
    assert "jobs" in rec_res
    assert len(rec_res["jobs"]) > 0

    # 5. get_candidate_profile
    prof_res = mcp_server.handle_call_tool("get_candidate_profile", {})
    assert "profile" in prof_res


# ==================== EVALUATION BENCHMARK TEST ====================

def test_evaluation_benchmark_metrics():
    """Verify that retrieval benchmark achieves high precision and MRR."""
    eval_results = evaluation.run_evaluation(k=5)
    assert eval_results["mean_precision_at_k"] >= 0.70
    assert eval_results["mean_mrr"] >= 0.80
    assert len(eval_results["details"]) == 10
