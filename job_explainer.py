"""
SkillPath AI - Grounded AI Job Explanation System
Generates structured, grounded explanations for candidate job matches using
Pydantic schema validation and Gemini / LLM APIs, with an offline rule-based fallback.
"""

import os
import json
import re
from typing import List, Optional
from pydantic import BaseModel, Field


class JobMatchExplanation(BaseModel):
    """
    Validated structured schema for job match explanations.
    Guarantees every explanation contains consistent, grounded fields.
    """
    match_summary: str = Field(
        ..., 
        description="A concise 1-2 sentence overview of candidate readiness for this role."
    )
    matching_skills: List[str] = Field(
        default_factory=list, 
        description="Skills possessed by the candidate that match the job requirements."
    )
    missing_skills: List[str] = Field(
        default_factory=list, 
        description="Key skills required or preferred by the job that the candidate lacks."
    )
    recommended_skills: List[str] = Field(
        default_factory=list, 
        description="Top 2-3 highest priority skills the candidate should focus on learning."
    )
    learning_suggestions: str = Field(
        ..., 
        description="Actionable project or topic recommendations to close the skill gap."
    )
    fit_verdict: str = Field(
        ..., 
        description="A candid, encouraging evaluation of the candidate's current alignment."
    )


def generate_rule_based_explanation(candidate_profile, scored_job):
    """
    Deterministic, transparent rule-based explanation generator.
    Guarantees 100% reliability when offline or when LLM API keys are not provided.
    """
    job_title = scored_job.get("title", "Role")
    company = scored_job.get("company", "Company")
    final_score = scored_job.get("final_match_score", 0.0)
    skill_score = scored_job.get("skill_score", 0.0)
    matching = scored_job.get("matching_skills", [])
    missing_req = scored_job.get("missing_required", [])
    missing_pref = scored_job.get("missing_preferred", [])

    all_missing = missing_req + missing_pref
    top_recommended = missing_req[:3] if missing_req else (missing_pref[:3] if missing_pref else ["Industry Best Practices"])

    # Match summary based on calculated score
    if final_score >= 80:
        summary = (
            f"Strong alignment! You have {skill_score:.0f}% of the required skills for "
            f"{job_title} at {company}, making you a competitive candidate."
        )
        verdict = "High Compatibility - You are ready to apply or polish your portfolio!"
    elif final_score >= 60:
        summary = (
            f"Good potential! You meet several key requirements for {job_title} at {company}, "
            f"with a {final_score:.0f}% overall match."
        )
        verdict = "Moderate Fit - Bridging a few core technical gaps will significantly boost your chances."
    elif final_score >= 40:
        summary = (
            f"Foundational match. You have foundational skills for {job_title}, "
            f"but this opening requires additional hands-on tool proficiencies."
        )
        verdict = "Growth Opportunity - Focus on hands-on project milestones before applying."
    else:
        summary = (
            f"Low immediate match for {job_title} at {company}. "
            f"This role expects technical domains not yet reflected in your profile."
        )
        verdict = "Alternative Path Recommended - Consider foundational prerequisites first."

    # Learning suggestions tailored to the missing skills
    if top_recommended:
        sug_text = (
            f"To become interview-ready for this role, prioritize mastering {', '.join(top_recommended)}. "
            f"We recommend building a targeted GitHub project integrating these tools and generating "
            f"a personalized SkillPath roadmap to track your daily progress."
        )
    else:
        sug_text = (
            f"Your skillset closely matches this position! Focus on practicing domain interview questions, "
            f"reviewing system architecture concepts, and refining your resume bullets."
        )

    return JobMatchExplanation(
        match_summary=summary,
        matching_skills=matching,
        missing_skills=all_missing,
        recommended_skills=top_recommended,
        learning_suggestions=sug_text,
        fit_verdict=verdict
    )


def extract_json_from_llm_response(text):
    """Safely extracts JSON payload from markdown fences or raw LLM output."""
    if not text:
        return None
    # 1. Match ```json ... ``` blocks
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass

    # 2. Match any raw { ... } block
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass

    return None


def explain_job_match(candidate_profile, scored_job):
    """
    Generates a structured, grounded explanation for a candidate's match with a job.
    Uses Gemini API if configured; otherwise seamlessly uses the deterministic rule-based engine.
    
    Returns:
      JobMatchExplanation (Pydantic model instance)
    """
    # Check for API provider
    provider = os.getenv("AI_PROVIDER", "").strip().lower()
    api_key = os.getenv("AI_API_KEY", "").strip() or os.getenv("GEMINI_API_KEY", "").strip()

    # If Gemini is available:
    if (provider == "gemini" or os.getenv("GEMINI_API_KEY")) and api_key:
        try:
            import requests

            target_model = os.getenv("AI_MODEL", "gemini-1.5-flash").strip()
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={api_key}"

            # Provide the EXACT calculated scores and skills to ensure zero hallucination
            prompt = f"""
You are the Career Match Engine for SkillPath AI. Explain the following pre-calculated match breakdown for a college student candidate.

CRITICAL INSTRUCTIONS:
- You MUST rely strictly on the pre-calculated metrics provided below.
- DO NOT invent or contradict the calculated scores or skill lists.
- Output ONLY valid JSON adhering strictly to this schema:
{{
  "match_summary": "1-2 sentence overview of candidate match",
  "matching_skills": {json.dumps(scored_job.get('matching_skills', []))},
  "missing_skills": {json.dumps(scored_job.get('missing_required', []) + scored_job.get('missing_preferred', []))},
  "recommended_skills": ["top 2-3 most critical skills candidate lacks"],
  "learning_suggestions": "actionable project/learning recommendations to bridge gaps",
  "fit_verdict": "brief, encouraging summary verdict"
}}

CANDIDATE:
Name: {candidate_profile.get('name', 'Student')}
Target Roles: {', '.join(candidate_profile.get('target_roles', []))}
Current Skills: {', '.join(candidate_profile.get('current_skills', []))}
Experience Level: {candidate_profile.get('experience_level', 'Internship')}

JOB OPPORTUNITY:
Title: {scored_job.get('title')}
Company: {scored_job.get('company')}
Location: {scored_job.get('location')} ({scored_job.get('job_type')})

PRE-CALCULATED GROUNDED METRICS:
- Final Composite Match Score: {scored_job.get('final_match_score')}%
- Skill Match Score: {scored_job.get('skill_score')}%
- Semantic Similarity: {scored_job.get('semantic_similarity')}%
- Experience Fit: {scored_job.get('experience_fit')}%
- Preference Match: {scored_job.get('preference_match')}%
- Matching Skills: {', '.join(scored_job.get('matching_skills', [])) or 'None'}
- Missing Required Skills: {', '.join(scored_job.get('missing_required', [])) or 'None'}
- Missing Preferred Skills: {', '.join(scored_job.get('missing_preferred', [])) or 'None'}

Return ONLY JSON.
"""
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.4}
            }
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed_json = extract_json_from_llm_response(raw_text)
                if parsed_json:
                    return JobMatchExplanation.model_validate(parsed_json)
        except Exception as e:
            print(f"[JobExplainer] Gemini API call note: {e}. Falling back to rule-based engine.")

    # Fallback to grounded rule-based engine
    return generate_rule_based_explanation(candidate_profile, scored_job)
