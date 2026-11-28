"""
SkillPath AI - Hybrid Job Matching and Ranking Algorithm

Implements a transparent, deterministic 4-part scoring formula:
  Final Score = (Skill Match * 0.40) + (Semantic Sim * 0.35) + (Experience Fit * 0.15) + (Preference Match * 0.10)

All component scores are normalized to 0 - 100%.
The code is written in clean, explainable student-friendly Python without black-box layers.
"""

from semantic_search import calculate_semantic_similarity, create_job_document_text


def normalize_skill(skill_name):
    """Normalizes skill strings for case-insensitive and punctuation-safe comparison."""
    if not skill_name:
        return ""
    return skill_name.strip().lower().replace("-", " ").replace(".", "")


def compute_skill_breakdown(candidate_skills, job):
    """
    Computes which skills match and which are missing between candidate and job.
    
    Returns:
      dict with:
        - matching_skills (list of original skill strings)
        - missing_required (list)
        - missing_preferred (list)
        - skill_score (float 0-100)
    """
    candidate_norm_map = {normalize_skill(s): s for s in candidate_skills if s.strip()}
    cand_norm_set = set(candidate_norm_map.keys())

    req_skills = job.get("required_skills", [])
    pref_skills = job.get("preferred_skills", [])

    matched = []
    missing_req = []
    missing_pref = []

    # Check required skills
    req_matches = 0
    for r in req_skills:
        n_r = normalize_skill(r)
        if n_r in cand_norm_set:
            matched.append(r)
            req_matches += 1
        else:
            missing_req.append(r)

    # Check preferred skills
    pref_matches = 0
    for p in pref_skills:
        n_p = normalize_skill(p)
        if n_p in cand_norm_set:
            if p not in matched:
                matched.append(p)
            pref_matches += 1
        else:
            missing_pref.append(p)

    # Calculate skill score (75% weight on required, 25% on preferred)
    req_ratio = (req_matches / len(req_skills)) if req_skills else 1.0
    pref_ratio = (pref_matches / len(pref_skills)) if pref_skills else 1.0

    if req_skills and pref_skills:
        skill_score = (req_ratio * 0.75) + (pref_ratio * 0.25)
    elif req_skills:
        skill_score = req_ratio
    elif pref_skills:
        skill_score = pref_ratio
    else:
        skill_score = 0.5  # Neutral if no skills listed

    return {
        "matching_skills": matched,
        "missing_required": missing_req,
        "missing_preferred": missing_pref,
        "skill_score": round(skill_score * 100, 1),
    }


def compute_experience_fit(candidate_level, job_level):
    """
    Calculates experience compatibility (0-100).
    Understands internship vs entry-level hierarchies.
    """
    c_lvl = (candidate_level or "internship").strip().lower()
    j_lvl = (job_level or "internship").strip().lower()

    if c_lvl == j_lvl:
        return 100.0

    # Level hierarchy ranks
    ranks = {
        "internship": 1,
        "entry-level": 2,
        "entry level": 2,
        "junior": 2,
        "mid-level": 3,
        "senior": 4,
    }

    c_rank = ranks.get(c_lvl, 1)
    j_rank = ranks.get(j_lvl, 1)

    diff = abs(c_rank - j_rank)
    if diff == 0:
        return 100.0
    elif diff == 1:
        # Candidate entry-level for intern = 90%; candidate intern for entry-level = 80%
        return 90.0 if c_rank > j_rank else 80.0
    elif diff == 2:
        return 50.0
    else:
        return 30.0


def compute_preference_match(profile, job):
    """
    Evaluates how closely the job aligns with candidate's location and role preferences.
    Score is 0-100.
    """
    # 1. Location match
    pref_locations = profile.get("preferred_locations", [])
    if isinstance(pref_locations, str):
        pref_locations = [l.strip() for l in pref_locations.split(",") if l.strip()]

    job_loc = (job.get("location") or "").lower()
    job_type = (job.get("job_type") or "").lower()

    if not pref_locations or "any" in [l.lower() for l in pref_locations]:
        loc_score = 100.0
    elif "remote" in job_type or "remote" in job_loc:
        loc_score = 100.0  # Remote jobs fit all candidates
    else:
        matched_loc = False
        for pl in pref_locations:
            if pl.lower() in job_loc or job_loc in pl.lower():
                matched_loc = True
                break
        loc_score = 100.0 if matched_loc else 40.0

    # 2. Target role match
    target_roles = profile.get("target_roles", [])
    if isinstance(target_roles, str):
        target_roles = [r.strip() for r in target_roles.split(",") if r.strip()]

    job_title = (job.get("title") or "").lower()
    job_cat = (job.get("category") or "").lower()

    if not target_roles:
        role_score = 80.0
    else:
        role_matched = False
        partial_matched = False
        for tr in target_roles:
            tr_lower = tr.lower()
            if tr_lower in job_title or tr_lower in job_cat:
                role_matched = True
                break
            # Check individual keywords (e.g. "python", "data", "ml")
            tr_words = [w for w in tr_lower.split() if len(w) > 2]
            if any(w in job_title or w in job_cat for w in tr_words):
                partial_matched = True

        if role_matched:
            role_score = 100.0
        elif partial_matched:
            role_score = 75.0
        else:
            role_score = 35.0

    # Preference score is the average of location and role match
    return round((loc_score * 0.5) + (role_score * 0.5), 1)


def score_and_match_job(candidate_profile, job, precomputed_semantic_sim=None):
    """
    Calculates the full match breakdown and final composite score for a single job.
    
    Formula:
      Final Score = (Skill Match * 0.40) + (Semantic Sim * 0.35) + 
                    (Experience Fit * 0.15) + (Preference Match * 0.10)
    """
    cand_skills = candidate_profile.get("current_skills", [])
    if isinstance(cand_skills, str):
        cand_skills = [s.strip() for s in cand_skills.split(",") if s.strip()]

    # 1. Skill Match (40%)
    skill_breakdown = compute_skill_breakdown(cand_skills, job)
    skill_score = skill_breakdown["skill_score"]

    # 2. Semantic Similarity (35%)
    if precomputed_semantic_sim is not None:
        semantic_sim = float(precomputed_semantic_sim)
    else:
        # Build profile summary for semantic comparison
        profile_summary = (
            f"Candidate targeting: {', '.join(candidate_profile.get('target_roles', []))}. "
            f"Skills: {', '.join(cand_skills)}. "
            f"Interests: {candidate_profile.get('career_interests', '')}. "
            f"Experience: {candidate_profile.get('experience_level', '')}."
        )
        job_doc = create_job_document_text(job)
        semantic_sim = calculate_semantic_similarity(profile_summary, job_doc)

    # 3. Experience Fit (15%)
    exp_fit = compute_experience_fit(
        candidate_profile.get("experience_level", "internship"),
        job.get("experience_level", "internship")
    )

    # 4. Preference Match (10%)
    pref_match = compute_preference_match(candidate_profile, job)

    # Final Composite Score (0 - 100)
    final_score = (skill_score * 0.40) + (semantic_sim * 0.35) + (exp_fit * 0.15) + (pref_match * 0.10)
    final_score = round(max(0.0, min(100.0, final_score)), 1)

    # Determine match rating badge
    if final_score >= 80:
        match_level = "High Match"
        badge_color = "green"
    elif final_score >= 60:
        match_level = "Moderate Match"
        badge_color = "blue"
    elif final_score >= 40:
        match_level = "Potential Fit"
        badge_color = "orange"
    else:
        match_level = "Low Match"
        badge_color = "gray"

    result = dict(job)
    result.update({
        "final_match_score": final_score,
        "match_level": match_level,
        "badge_color": badge_color,
        "skill_score": skill_score,
        "semantic_similarity": semantic_sim,
        "experience_fit": exp_fit,
        "preference_match": pref_match,
        "matching_skills": skill_breakdown["matching_skills"],
        "missing_required": skill_breakdown["missing_required"],
        "missing_preferred": skill_breakdown["missing_preferred"],
    })
    return result


def rank_jobs_for_candidate(candidate_profile, jobs_list=None, filters=None, top_k=20):
    """
    Ranks job listings for a candidate profile based on the hybrid matching formula.
    Sorts jobs descending by final_match_score.
    """
    if jobs_list is None:
        from semantic_search import search_jobs_semantic
        cand_skills = candidate_profile.get("current_skills", [])
        if isinstance(cand_skills, list):
            cand_skills_str = ", ".join(cand_skills)
        else:
            cand_skills_str = str(cand_skills)

        target_roles = candidate_profile.get("target_roles", [])
        if isinstance(target_roles, list):
            roles_str = ", ".join(target_roles)
        else:
            roles_str = str(target_roles)

        profile_summary = (
            f"Target Roles: {roles_str}. "
            f"Current Skills: {cand_skills_str}. "
            f"Interests: {candidate_profile.get('career_interests', '')}."
        )
        # Efficiently fetch all candidate jobs with vector similarity precomputed via FAISS
        jobs_list = search_jobs_semantic(query=profile_summary, top_k=200, filters=filters)

    if not jobs_list:
        return []

    scored_jobs = []
    for job in jobs_list:
        precomputed_sim = job.get("semantic_similarity")
        scored_job = score_and_match_job(candidate_profile, job, precomputed_semantic_sim=precomputed_sim)
        scored_jobs.append(scored_job)

    # Sort descending by final score
    scored_jobs.sort(key=lambda j: j["final_match_score"], reverse=True)
    return scored_jobs[:top_k]
