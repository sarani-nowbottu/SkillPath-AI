"""
job_database.py - SQLite Database Module for Jobs, Candidate Profiles & Saved Listings
Integrates directly with SkillPath AI's skillpath.db database.
"""

import sqlite3
import json
import os
from datetime import datetime
from database import get_db_connection, DB_PATH
from sample_jobs_data import generate_sample_jobs, JOB_CATEGORIES, LOCATIONS as POPULAR_LOCATIONS, JOB_TYPES

def init_job_tables():
    """Initializes tables for jobs, candidate profiles, and saved listings."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        description TEXT NOT NULL,
        required_skills_json TEXT NOT NULL,
        preferred_skills_json TEXT NOT NULL,
        experience_level TEXT NOT NULL,
        location TEXT NOT NULL,
        job_type TEXT NOT NULL,
        category TEXT NOT NULL,
        application_url TEXT,
        source TEXT DEFAULT 'SkillPath Demo Network',
        date_added TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS candidate_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE NOT NULL,
        name TEXT DEFAULT '',
        current_skills_json TEXT NOT NULL DEFAULT '[]',
        target_roles_json TEXT NOT NULL DEFAULT '[]',
        preferred_locations_json TEXT NOT NULL DEFAULT '[]',
        preferred_job_types_json TEXT NOT NULL DEFAULT '[]',
        experience_level TEXT NOT NULL DEFAULT 'Internship',
        education TEXT,
        career_interests TEXT,
        preferred_technologies_json TEXT DEFAULT '[]',
        skills_to_learn_json TEXT DEFAULT '[]',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS saved_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        job_id TEXT NOT NULL,
        notes TEXT,
        saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(student_id, job_id)
    );

    CREATE INDEX IF NOT EXISTS idx_jobs_category ON jobs(category);
    CREATE INDEX IF NOT EXISTS idx_jobs_location ON jobs(location);
    CREATE INDEX IF NOT EXISTS idx_saved_student ON saved_jobs(student_id);
    """)

    conn.commit()
    conn.close()

def seed_jobs_if_empty():
    """Seeds 130 sample jobs if the jobs table is empty. Idempotent."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as cnt FROM jobs")
    count = cursor.fetchone()["cnt"]

    if count >= 100:
        conn.close()
        return count

    # Generate and insert sample jobs
    sample_jobs = generate_sample_jobs()
    for j in sample_jobs:
        cursor.execute("""
            INSERT OR IGNORE INTO jobs 
            (job_id, title, company, description, required_skills_json, preferred_skills_json, 
             experience_level, location, job_type, category, application_url, source, date_added)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            j["job_id"],
            j["title"],
            j["company"],
            j["description"],
            json.dumps(j["required_skills"]),
            json.dumps(j["preferred_skills"]),
            j["experience_level"],
            j["location"],
            j["job_type"],
            j["category"],
            j["application_url"],
            j["source"],
            j["date_added"]
        ))

    conn.commit()
    cursor.execute("SELECT COUNT(*) as cnt FROM jobs")
    final_count = cursor.fetchone()["cnt"]
    conn.close()
    return final_count

def _format_job_row(row):
    """Converts a SQLite Row object into a clean dictionary with parsed lists."""
    if not row:
        return None
    d = dict(row)
    try:
        d["required_skills"] = json.loads(d.get("required_skills_json") or "[]")
    except Exception:
        d["required_skills"] = []
    try:
        d["preferred_skills"] = json.loads(d.get("preferred_skills_json") or "[]")
    except Exception:
        d["preferred_skills"] = []
    return d

def get_all_jobs(filters=None):
    """Retrieves all jobs with optional filters (category, location, experience_level, job_type, search)."""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM jobs WHERE 1=1"
    params = []

    if filters:
        if filters.get("category") and filters["category"] != "All Categories":
            query += " AND category = ?"
            params.append(filters["category"])
        if filters.get("location") and filters["location"] != "All Locations":
            query += " AND location = ?"
            params.append(filters["location"])
        if filters.get("experience_level") and filters["experience_level"] != "All Levels":
            query += " AND experience_level = ?"
            params.append(filters["experience_level"])
        if filters.get("job_type") and filters["job_type"] != "All Types":
            query += " AND job_type = ?"
            params.append(filters["job_type"])
        if filters.get("keyword"):
            kw = f"%{filters['keyword']}%"
            query += " AND (title LIKE ? OR description LIKE ? OR company LIKE ?)"
            params.extend([kw, kw, kw])

    query += " ORDER BY id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [_format_job_row(r) for r in rows]

def get_job_by_id(job_id):
    """Fetches a single job by either string job_id (e.g. 'JOB-PY-101') or numeric database id."""
    conn = get_db_connection()
    cursor = conn.cursor()

    if isinstance(job_id, int) or (isinstance(job_id, str) and job_id.isdigit()):
        cursor.execute("SELECT * FROM jobs WHERE id = ?", (int(job_id),))
    else:
        cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (str(job_id),))

    row = cursor.fetchone()
    conn.close()
    return _format_job_row(row)

def save_candidate_profile(student_id, profile_data):
    """Creates or updates a candidate profile in SQLite."""
    conn = get_db_connection()
    cursor = conn.cursor()

    name = profile_data.get("name", "")
    current_skills_json = json.dumps(profile_data.get("current_skills", []))
    target_roles_json = json.dumps(profile_data.get("target_roles", []))
    preferred_locations_json = json.dumps(profile_data.get("preferred_locations", []))
    preferred_job_types_json = json.dumps(profile_data.get("preferred_job_types", []))
    preferred_technologies_json = json.dumps(profile_data.get("preferred_technologies", []))
    skills_to_learn_json = json.dumps(profile_data.get("skills_to_learn", []))

    cursor.execute("""
        INSERT INTO candidate_profiles 
        (student_id, name, current_skills_json, target_roles_json, preferred_locations_json, 
         preferred_job_types_json, experience_level, education, career_interests, 
         preferred_technologies_json, skills_to_learn_json, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(student_id) DO UPDATE SET
            name = excluded.name,
            current_skills_json = excluded.current_skills_json,
            target_roles_json = excluded.target_roles_json,
            preferred_locations_json = excluded.preferred_locations_json,
            preferred_job_types_json = excluded.preferred_job_types_json,
            experience_level = excluded.experience_level,
            education = excluded.education,
            career_interests = excluded.career_interests,
            preferred_technologies_json = excluded.preferred_technologies_json,
            skills_to_learn_json = excluded.skills_to_learn_json,
            updated_at = CURRENT_TIMESTAMP
    """, (
        student_id,
        name,
        current_skills_json,
        target_roles_json,
        preferred_locations_json,
        preferred_job_types_json,
        profile_data.get("experience_level", "Internship"),
        profile_data.get("education", ""),
        profile_data.get("career_interests", ""),
        preferred_technologies_json,
        skills_to_learn_json
    ))

    conn.commit()
    conn.close()
    return True

def get_candidate_profile(student_id="demo_student"):
    """
    Retrieves the candidate profile for a student.
    Returns a realistic default candidate profile if not yet saved in SQLite.
    """
    if not student_id:
        student_id = "demo_student"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidate_profiles WHERE student_id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {
            "student_id": student_id,
            "name": "Alex Chen",
            "current_skills": ["Python", "Flask", "SQL", "Git", "REST APIs", "Docker"],
            "target_roles": ["Python Developer Intern", "Backend Developer Intern", "AI/ML Intern"],
            "preferred_locations": ["Bangalore", "Hyderabad", "Remote"],
            "preferred_job_types": ["Remote", "Hybrid"],
            "experience_level": "Internship",
            "education": "B.Tech in Computer Science (3rd Year)",
            "career_interests": "Building scalable backend services and intelligent AI/ML applications",
            "preferred_technologies": ["Python", "PyTorch", "FastAPI", "SQLite", "PostgreSQL"],
            "skills_to_learn": ["FastAPI", "Kubernetes", "Vector Databases", "LangChain"]
        }

    d = dict(row)
    d["name"] = d.get("name", "")
    d["current_skills"] = json.loads(d.get("current_skills_json") or "[]")
    d["target_roles"] = json.loads(d.get("target_roles_json") or "[]")
    d["preferred_locations"] = json.loads(d.get("preferred_locations_json") or "[]")
    d["preferred_job_types"] = json.loads(d.get("preferred_job_types_json") or "[]")
    d["preferred_technologies"] = json.loads(d.get("preferred_technologies_json") or "[]")
    d["skills_to_learn"] = json.loads(d.get("skills_to_learn_json") or "[]")
    return d

def toggle_save_job(student_id, job_id, notes=None):
    """Toggles saving/unsaving a job. Returns True if now saved, False if now unsaved."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM saved_jobs WHERE student_id = ? AND job_id = ?", (student_id, str(job_id)))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("DELETE FROM saved_jobs WHERE id = ?", (existing["id"],))
        conn.commit()
        conn.close()
        return False  # job was unsaved
    else:
        cursor.execute("""
            INSERT INTO saved_jobs (student_id, job_id, notes)
            VALUES (?, ?, ?)
        """, (student_id, str(job_id), notes or ""))
        conn.commit()
        conn.close()
        return True  # job was saved

def get_saved_jobs(student_id):
    """Retrieves full job details for all jobs saved by the student."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT j.*, s.saved_at, s.notes
        FROM saved_jobs s
        JOIN jobs j ON (j.job_id = s.job_id OR CAST(j.id AS TEXT) = s.job_id)
        WHERE s.student_id = ?
        ORDER BY s.saved_at DESC
    """, (student_id,))

    rows = cursor.fetchall()
    conn.close()
    return [_format_job_row(r) for r in rows]

def is_job_saved(student_id, job_id):
    """Returns True if the student has saved this job, else False."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM saved_jobs 
        WHERE student_id = ? AND (job_id = ? OR job_id = CAST(? AS TEXT))
        LIMIT 1
    """, (student_id, str(job_id), str(job_id)))
    saved = bool(cursor.fetchone())
    conn.close()
    return saved
