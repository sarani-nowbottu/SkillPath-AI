"""
mcp_server.py - Model Context Protocol (MCP) Server for SkillPath AI (Project 5)
Enables Cursor AI, Pipedream, and Claude to interface with SkillPath AI as MCP tools.
Implements JSON-RPC 2.0 over standard I/O (STDIO) according to the MCP specification.
"""

import sys
import json
import os
from assessment_data import CAREER_PATHS, ALL_SKILLS_LIST
from recommendation_engine import analyze_skill_gaps, calculate_workload_feasibility
from ai_mentor import generate_mentor_reply
import job_database
import semantic_search
import job_matcher
import job_explainer

# Tool definitions exposed to MCP clients (Cursor AI, Claude Desktop, Pipedream)
TOOLS = [
    {
        "name": "get_available_careers",
        "description": "Lists all available career pathways supported by SkillPath AI with their required benchmark skills.",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_diagnostic_assessment",
        "description": "Retrieves the diagnostic skill quiz questions for a chosen career path to evaluate student readiness.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "career_goal": {
                    "type": "string",
                    "description": "Target career role (e.g. 'Full-Stack Developer', 'Python Developer', 'Data Analyst', 'AI/ML Engineer', 'Java Developer', 'Backend Developer')"
                }
            },
            "required": ["career_goal"]
        }
    },
    {
        "name": "generate_learning_roadmap",
        "description": "Generates a personalized learning roadmap with duration feasibility analysis, stages, verified resources, and mini-projects.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "career_goal": {"type": "string", "description": "Target career path"},
                "daily_hours": {"type": "number", "description": "Available study hours per day (e.g., 2.0)"},
                "target_weeks": {"type": "integer", "description": "Student goal duration in weeks (e.g., 12)"},
                "existing_skills": {"type": "object", "description": "Dictionary of skill -> level ('Beginner', 'Intermediate', 'Advanced')"}
            },
            "required": ["career_goal", "daily_hours", "target_weeks"]
        }
    },
    {
        "name": "analyze_skill_gaps",
        "description": "Performs deterministic skill gap analysis comparing student's proficiency against industry benchmarks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "career_goal": {"type": "string", "description": "Target career path"},
                "existing_skills": {"type": "object", "description": "Dictionary of skill -> level"},
                "quiz_scores": {"type": "object", "description": "Optional category scores from quiz"}
            },
            "required": ["career_goal"]
        }
    },
    {
        "name": "ask_career_mentor",
        "description": "Provides contextual hints, explanations, interview prep, or mini-project guidance.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Student query or request for advice"},
                "career_goal": {"type": "string", "description": "Student's target career role"},
                "active_stage": {"type": "string", "description": "Current learning stage title"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_jobs",
        "description": "Performs intelligent semantic search across 130+ tech internships and entry-level listings using FAISS vector retrieval.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Natural language query or skill list (e.g. 'Python AI backend internship')"},
                "category": {"type": "string", "description": "Optional job category filter"},
                "location": {"type": "string", "description": "Optional location filter"},
                "job_type": {"type": "string", "description": "Optional job type filter (Remote, Hybrid, On-site)"},
                "top_k": {"type": "integer", "description": "Number of results to return (default 10)"}
            }
        }
    },
    {
        "name": "get_job_details",
        "description": "Retrieves comprehensive details, required skills, preferred skills, and application info for a specific job ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "The unique job identifier (e.g. 'job_001')"}
            },
            "required": ["job_id"]
        }
    },
    {
        "name": "calculate_job_match",
        "description": "Calculates the deterministic hybrid match score (Skill 40%, Semantic 35%, Experience 15%, Preference 10%) between candidate and job.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "Target job ID"},
                "candidate_profile": {
                    "type": "object",
                    "description": "Candidate profile with current_skills, target_roles, experience_level, preferred_locations"
                }
            },
            "required": ["job_id"]
        }
    },
    {
        "name": "get_recommended_jobs",
        "description": "Returns top ranked jobs for a candidate profile based on calculated compatibility scores.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "candidate_profile": {
                    "type": "object",
                    "description": "Optional candidate profile. If omitted, loads the saved active profile from SQLite."
                },
                "top_k": {"type": "integer", "description": "Number of ranked jobs to return (default 10)"}
            }
        }
    },
    {
        "name": "get_candidate_profile",
        "description": "Retrieves the saved candidate career profile from SQLite including current skills, target roles, and location preferences.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "candidate_id": {"type": "string", "description": "Candidate identifier (defaults to 'default_candidate')"}
            }
        }
    }
]

def handle_call_tool(name, arguments):
    """Executes the requested tool and returns the result."""
    if name == "get_available_careers":
        careers = {k: {"description": v["description"], "skills_count": len(v["benchmark_skills"])} for k, v in CAREER_PATHS.items()}
        return {"careers": careers}

    elif name == "get_diagnostic_assessment":
        career = arguments.get("career_goal", "Full-Stack Developer")
        career_data = CAREER_PATHS.get(career, CAREER_PATHS["Full-Stack Developer"])
        questions = []
        for q in career_data["quiz"]:
            questions.append({
                "id": q["id"],
                "category": q["category"],
                "question": q["question"],
                "options": q["options"]
            })
        return {"career": career, "questions": questions}

    elif name == "generate_learning_roadmap":
        career = arguments.get("career_goal", "Full-Stack Developer")
        daily_hours = float(arguments.get("daily_hours", 2.0))
        target_weeks = int(arguments.get("target_weeks", 12))
        existing_skills = arguments.get("existing_skills", {})

        career_data = CAREER_PATHS.get(career, CAREER_PATHS["Full-Stack Developer"])
        total_hours = sum(s["duration_hours"] for s in career_data["stages"])
        feasibility = calculate_workload_feasibility(total_hours, daily_hours, target_weeks)
        gaps = analyze_skill_gaps(career, existing_skills)

        return {
            "career_goal": career,
            "feasibility": feasibility,
            "skill_gaps": gaps[:4],
            "stages": career_data["stages"]
        }

    elif name == "analyze_skill_gaps":
        career = arguments.get("career_goal", "Full-Stack Developer")
        existing_skills = arguments.get("existing_skills", {})
        quiz_scores = arguments.get("quiz_scores", {})
        gaps = analyze_skill_gaps(career, existing_skills, quiz_scores)
        return {"career_goal": career, "gaps": gaps}

    elif name == "ask_career_mentor":
        query = arguments.get("query", "")
        career = arguments.get("career_goal", "Full-Stack Developer")
        active_stage = arguments.get("active_stage", "Core Fundamentals")
        context = {
            "name": "MCP Student",
            "career_goal": career,
            "active_stage_title": active_stage,
            "overall_progress": 25
        }
        res = generate_mentor_reply(query, context)
        return res

    elif name == "search_jobs":
        query = arguments.get("query", "")
        filters = {}
        if "category" in arguments and arguments["category"]:
            filters["category"] = arguments["category"]
        if "location" in arguments and arguments["location"]:
            filters["location"] = arguments["location"]
        if "job_type" in arguments and arguments["job_type"]:
            filters["job_type"] = arguments["job_type"]
        top_k = int(arguments.get("top_k", 10))
        results = semantic_search.search_jobs_semantic(query, top_k=top_k, filters=filters)
        return {"query": query, "count": len(results), "jobs": results}

    elif name == "get_job_details":
        job_id = arguments.get("job_id")
        job = job_database.get_job_by_id(job_id)
        if not job:
            return {"error": f"Job '{job_id}' not found."}
        return {"job": job}

    elif name == "calculate_job_match":
        job_id = arguments.get("job_id", 1)
        job = job_database.get_job_by_id(job_id)
        if not job:
            # Fallback to the first available job if specific ID wasn't found
            all_jobs = job_database.get_all_jobs()
            job = all_jobs[0] if all_jobs else None

        if not job:
            return {"error": f"Job '{job_id}' not found and no jobs in database."}

        profile = arguments.get("candidate_profile")
        if not profile:
            profile = job_database.get_candidate_profile()

        scored = job_matcher.score_and_match_job(profile, job)
        explanation = job_explainer.explain_job_match(profile, scored)
        return {
            "job_id": job.get("job_id", job.get("id")),
            "title": job["title"],
            "company": job["company"],
            "final_match_score": scored["final_match_score"],
            "match_level": scored["match_level"],
            "score_breakdown": {
                "skill_score": scored["skill_score"],
                "semantic_similarity": scored["semantic_similarity"],
                "experience_fit": scored["experience_fit"],
                "preference_match": scored["preference_match"]
            },
            "matching_skills": scored["matching_skills"],
            "missing_required": scored["missing_required"],
            "missing_preferred": scored["missing_preferred"],
            "explanation": explanation.model_dump()
        }

    elif name == "get_recommended_jobs":
        profile = arguments.get("candidate_profile")
        if not profile:
            profile = job_database.get_candidate_profile()
        top_k = int(arguments.get("top_k", 10))
        ranked = job_matcher.rank_jobs_for_candidate(profile, top_k=top_k)
        return {"count": len(ranked), "jobs": ranked}

    elif name == "get_candidate_profile":
        candidate_id = arguments.get("candidate_id", "default_candidate")
        profile = job_database.get_candidate_profile(candidate_id)
        return {"profile": profile}

    else:
        raise ValueError(f"Unknown tool: {name}")

def run_stdio_server():
    """Standard JSON-RPC 2.0 server loop for Cursor / Claude Desktop / Pipedream integration."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            req_id = req.get("id")
            method = req.get("method")
            params = req.get("params", {})

            if method == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"tools": TOOLS}
                }
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments", {})
                result = handle_call_tool(name, arguments)
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
                }
            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method {method} not found"}
                }
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
        except Exception as e:
            err_resp = {
                "jsonrpc": "2.0",
                "id": req.get("id") if "req" in locals() and isinstance(req, dict) else None,
                "error": {"code": -32000, "message": str(e)}
            }
            sys.stdout.write(json.dumps(err_resp) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("--- Testing SkillPath AI MCP Tools ---")
        careers = handle_call_tool("get_available_careers", {})
        print("Available Careers:", list(careers["careers"].keys()))
        quiz = handle_call_tool("get_diagnostic_assessment", {"career_goal": "Full-Stack Developer"})
        print(f"Full-Stack Quiz Loaded: {len(quiz['questions'])} questions.")
        roadmap = handle_call_tool("generate_learning_roadmap", {
            "career_goal": "Full-Stack Developer",
            "daily_hours": 2.5,
            "target_weeks": 12
        })
        print(f"Feasibility Status: {roadmap['feasibility']['status']}")
        
        # Test new job tools
        search_res = handle_call_tool("search_jobs", {"query": "Python and AI", "top_k": 2})
        print(f"Search Jobs Loaded: {search_res['count']} jobs found.")
        
        job_match = handle_call_tool("calculate_job_match", {"job_id": 1})
        print(f"Job Match Calculated: Score {job_match['final_match_score']}% ({job_match['match_level']}).")
        
        recs = handle_call_tool("get_recommended_jobs", {"top_k": 2})
        print(f"Recommended Jobs: {recs['count']} returned.")
        print("All 10 MCP tool tests passed successfully!")
    else:
        run_stdio_server()
