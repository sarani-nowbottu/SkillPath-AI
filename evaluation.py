"""
SkillPath AI - Job Retrieval & Matching Evaluation Benchmark
Evaluates Information Retrieval and ranking quality using Precision@K, Recall@K,
and Mean Reciprocal Rank (MRR) across realistic student queries and candidate profiles.
"""

import json
from semantic_search import search_jobs_semantic
from job_database import get_all_jobs
import job_matcher

# 10 realistic evaluation benchmark test cases with ground-truth relevance criteria
BENCHMARK_TEST_CASES = [
    {
        "id": "query_01",
        "name": "Python Backend Query",
        "query": "Python developer intern working with Django or Flask and REST APIs",
        "relevant_category": "Python Developer Intern",
        "relevant_keywords": ["python", "django", "flask", "rest"],
        "min_relevant_count": 8
    },
    {
        "id": "query_02",
        "name": "Generative AI & LLMs",
        "query": "AI internships where I can build intelligent applications using Python and LLMs",
        "relevant_category": "Generative AI Intern",
        "relevant_keywords": ["llm", "generative ai", "langchain", "prompt"],
        "min_relevant_count": 8
    },
    {
        "id": "query_03",
        "name": "Data Analyst SQL & PowerBI",
        "query": "Data analyst internship analyzing data with SQL, Excel, and PowerBI dashboards",
        "relevant_category": "Data Analyst Intern",
        "relevant_keywords": ["sql", "powerbi", "tableau", "excel", "analytics"],
        "min_relevant_count": 8
    },
    {
        "id": "query_04",
        "name": "Cloud DevOps Kubernetes",
        "query": "Cloud infrastructure and DevOps intern with Docker, Kubernetes and CI/CD pipelines",
        "relevant_category": "Cloud/DevOps Intern",
        "relevant_keywords": ["docker", "kubernetes", "cloud", "aws", "devops"],
        "min_relevant_count": 8
    },
    {
        "id": "query_05",
        "name": "Machine Learning PyTorch",
        "query": "Machine learning model training with PyTorch, Scikit-Learn and Pandas",
        "relevant_category": "Machine Learning Intern",
        "relevant_keywords": ["pytorch", "machine learning", "scikit", "tensorflow"],
        "min_relevant_count": 8
    },
    {
        "id": "query_06",
        "name": "Full Stack React & Node",
        "query": "Full stack web development intern building frontends with React and backends with Node",
        "relevant_category": "Full Stack Developer Intern",
        "relevant_keywords": ["react", "node", "full stack", "javascript"],
        "min_relevant_count": 8
    },
    {
        "id": "query_07",
        "name": "Software Engineer C++ DSA",
        "query": "Software engineering internship focused on data structures, algorithms and system software in C++",
        "relevant_category": "Software Engineer Intern",
        "relevant_keywords": ["c++", "data structures", "algorithms", "software"],
        "min_relevant_count": 8
    },
    {
        "id": "query_08",
        "name": "Data Science Predictive Modeling",
        "query": "Data science intern building statistical models and machine learning pipelines",
        "relevant_category": "Data Science Intern",
        "relevant_keywords": ["data science", "statistics", "predictive", "python"],
        "min_relevant_count": 8
    },
    {
        "id": "query_09",
        "name": "AI/ML Computer Vision",
        "query": "AI ML intern developing computer vision and deep learning models",
        "relevant_category": "AI/ML Intern",
        "relevant_keywords": ["computer vision", "deep learning", "opencv", "ai"],
        "min_relevant_count": 8
    },
    {
        "id": "query_10",
        "name": "Backend Microservices Go/Java",
        "query": "Backend developer intern building high performance APIs and distributed databases",
        "relevant_category": "Backend Developer Intern",
        "relevant_keywords": ["backend", "microservices", "api", "database"],
        "min_relevant_count": 8
    }
]


def is_job_relevant(job, test_case):
    """Determines whether a job is ground-truth relevant to the benchmark test case."""
    # Direct category match
    if job.get("category") == test_case["relevant_category"]:
        return True

    # Or contains 2+ relevant keywords in title or description
    text = (job.get("title", "") + " " + job.get("description", "")).lower()
    matches = sum(1 for kw in test_case["relevant_keywords"] if kw in text)
    return matches >= 2


def calculate_precision_at_k(retrieved_jobs, test_case, k=5):
    """Calculates Precision@K: (number of relevant jobs in top-K) / K."""
    top_k_jobs = retrieved_jobs[:k]
    if not top_k_jobs:
        return 0.0

    relevant_count = sum(1 for job in top_k_jobs if is_job_relevant(job, test_case))
    return round(relevant_count / len(top_k_jobs), 3)


def calculate_recall_at_k(retrieved_jobs, test_case, total_relevant_in_db, k=5):
    """Calculates Recall@K: (number of relevant jobs in top-K) / (total relevant in DB)."""
    if total_relevant_in_db == 0:
        return 1.0

    top_k_jobs = retrieved_jobs[:k]
    relevant_count = sum(1 for job in top_k_jobs if is_job_relevant(job, test_case))
    return round(relevant_count / total_relevant_in_db, 3)


def calculate_mrr(retrieved_jobs, test_case):
    """Calculates Reciprocal Rank: 1 / (rank of first relevant job)."""
    for rank, job in enumerate(retrieved_jobs, start=1):
        if is_job_relevant(job, test_case):
            return round(1.0 / rank, 3)
    return 0.0


def run_evaluation(k=5):
    """
    Executes benchmark evaluation across all 10 test cases.
    Computes Mean Precision@K, Mean Recall@K, and Mean Reciprocal Rank (MRR).
    """
    all_jobs = get_all_jobs()
    results = []

    p_scores = []
    r_scores = []
    mrr_scores = []

    for test_case in BENCHMARK_TEST_CASES:
        # Ground-truth total relevant in database
        total_relevant = sum(1 for j in all_jobs if is_job_relevant(j, test_case))

        # Retrieve top jobs using semantic search
        retrieved = search_jobs_semantic(test_case["query"], top_k=20)

        p_at_k = calculate_precision_at_k(retrieved, test_case, k=k)
        r_at_k = calculate_recall_at_k(retrieved, test_case, total_relevant, k=k)
        reciprocal_rank = calculate_mrr(retrieved, test_case)

        p_scores.append(p_at_k)
        r_scores.append(r_at_k)
        mrr_scores.append(reciprocal_rank)

        results.append({
            "test_id": test_case["id"],
            "name": test_case["name"],
            "query": test_case["query"],
            "target_category": test_case["relevant_category"],
            "total_relevant_in_db": total_relevant,
            "precision_at_k": p_at_k,
            "recall_at_k": r_at_k,
            "reciprocal_rank": reciprocal_rank,
            "top_job_title": retrieved[0]["title"] if retrieved else "None",
            "top_job_sim": retrieved[0]["semantic_similarity"] if retrieved else 0.0
        })

    mean_precision = round(sum(p_scores) / len(p_scores), 3) if p_scores else 0.0
    mean_recall = round(sum(r_scores) / len(r_scores), 3) if r_scores else 0.0
    mean_mrr = round(sum(mrr_scores) / len(mrr_scores), 3) if mrr_scores else 0.0

    return {
        "k": k,
        "mean_precision_at_k": mean_precision,
        "mean_recall_at_k": mean_recall,
        "mean_mrr": mean_mrr,
        "details": results
    }


if __name__ == "__main__":
    print("--- Running SkillPath AI Retrieval Evaluation ---")
    eval_res = run_evaluation(k=5)
    print(f"Mean Precision@5: {eval_res['mean_precision_at_k'] * 100:.1f}%")
    print(f"Mean Recall@5:    {eval_res['mean_recall_at_k'] * 100:.1f}%")
    print(f"Mean MRR:         {eval_res['mean_mrr']:.3f}")
    print("\nDetailed Per-Query Breakdown:")
    for d in eval_res["details"]:
        print(f"  [{d['test_id']}] {d['name']}: P@5={d['precision_at_k']}, MRR={d['reciprocal_rank']} (Top: {d['top_job_title']})")
