"""
SkillPath AI - Semantic Job Search Engine
Uses Sentence Transformers ('all-MiniLM-L6-v2') and FAISS for vector similarity search,
with an automatic TF-IDF fallback when vector models are unavailable.
"""

import os
import json
import numpy as np

# Prevent huggingface from making network calls when running offline in sandbox
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

# Global cached model and index instances
_EMBEDDING_MODEL = None
_FAISS_INDEX = None
_INDEXED_JOB_IDS = []
_INDEXED_JOB_TEXTS = []

CACHE_EMBEDDINGS_FILE = "job_embeddings.npy"
CACHE_IDS_FILE = "job_ids.json"


def get_embedding_model():
    """
    Lazy loads the SentenceTransformer embedding model.
    Returns None if the library is not installed or loading fails.
    """
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is not None:
        return _EMBEDDING_MODEL

    try:
        from sentence_transformers import SentenceTransformer
        # Use standard student-accessible compact model (384 dimensions)
        try:
            _EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
        except Exception:
            _EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
        return _EMBEDDING_MODEL
    except Exception as e:
        print(f"[SemanticSearch] SentenceTransformer could not be loaded: {e}. Falling back to TF-IDF.")
        return None


def create_job_document_text(job):
    """
    Combines key job attributes into a single descriptive text for semantic search.
    This gives the vector embedding rich context about roles, skills, and expectations.
    """
    req_skills = ", ".join(job.get("required_skills", []))
    pref_skills = ", ".join(job.get("preferred_skills", []))
    
    text = (
        f"Title: {job.get('title', '')}. "
        f"Company: {job.get('company', '')}. "
        f"Category: {job.get('category', '')}. "
        f"Experience Level: {job.get('experience_level', '')}. "
        f"Location: {job.get('location', '')} ({job.get('job_type', '')}). "
        f"Required Skills: {req_skills}. "
        f"Preferred Skills: {pref_skills}. "
        f"Description: {job.get('description', '')}"
    )
    return text.strip()


def build_or_load_faiss_index(jobs=None, force_rebuild=False):
    """
    Builds or loads a FAISS cosine-similarity index for all jobs.
    Uses cached embeddings on disk to prevent slow recomputation.
    """
    global _FAISS_INDEX, _INDEXED_JOB_IDS, _INDEXED_JOB_TEXTS

    if not force_rebuild and _FAISS_INDEX is not None:
        return _FAISS_INDEX, _INDEXED_JOB_IDS

    if jobs is None:
        from job_database import get_all_jobs
        jobs = get_all_jobs()

    if not jobs:
        return None, []

    current_job_ids = [j["id"] for j in jobs]
    job_texts = [create_job_document_text(j) for j in jobs]
    _INDEXED_JOB_TEXTS = job_texts

    model = get_embedding_model()
    if model is None:
        return None, current_job_ids

    try:
        import faiss

        # Check if saved cache is valid and matches the current jobs
        use_cache = False
        if not force_rebuild and os.path.exists(CACHE_EMBEDDINGS_FILE) and os.path.exists(CACHE_IDS_FILE):
            try:
                with open(CACHE_IDS_FILE, "r", encoding="utf-8") as f:
                    cached_ids = json.load(f)
                if cached_ids == current_job_ids:
                    embeddings = np.load(CACHE_EMBEDDINGS_FILE)
                    use_cache = True
            except Exception:
                use_cache = False

        if not use_cache:
            # Generate new embeddings and normalize them for Cosine Similarity (Inner Product)
            embeddings = model.encode(job_texts, convert_to_numpy=True, normalize_embeddings=True)
            embeddings = embeddings.astype(np.float32)

            # Save to disk for fast reuse
            try:
                np.save(CACHE_EMBEDDINGS_FILE, embeddings)
                with open(CACHE_IDS_FILE, "w", encoding="utf-8") as f:
                    json.dump(current_job_ids, f)
            except Exception as save_err:
                print(f"[SemanticSearch] Note: Could not cache embeddings to disk: {save_err}")

        # IndexFlatIP calculates inner product, which equals cosine similarity for normalized vectors
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)

        _FAISS_INDEX = index
        _INDEXED_JOB_IDS = current_job_ids
        return _FAISS_INDEX, _INDEXED_JOB_IDS

    except Exception as e:
        print(f"[SemanticSearch] FAISS index error: {e}. Falling back to TF-IDF.")
        return None, current_job_ids


def tfidf_search_fallback(query, candidate_jobs, top_k=20):
    """
    Reliable scikit-learn TF-IDF fallback when FAISS or SentenceTransformers are unavailable.
    Guarantees 100% offline retrieval without crashing.
    """
    if not candidate_jobs:
        return []

    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        corpus = [create_job_document_text(j) for j in candidate_jobs]
        corpus.append(query)

        vectorizer = TfidfVectorizer(stop_words="english", lowercase=True)
        tfidf_matrix = vectorizer.fit_transform(corpus)

        job_vectors = tfidf_matrix[:-1]
        query_vector = tfidf_matrix[-1:]

        similarities = cosine_similarity(query_vector, job_vectors)[0]

        scored_jobs = []
        for idx, job in enumerate(candidate_jobs):
            # Scale similarity to 0 - 100
            score = round(float(similarities[idx]) * 100, 1)
            job_copy = dict(job)
            job_copy["semantic_similarity"] = score
            scored_jobs.append((job_copy, score))

        scored_jobs.sort(key=lambda x: x[1], reverse=True)
        return scored_jobs[:top_k]

    except Exception as e:
        print(f"[SemanticSearch] TF-IDF search fallback error: {e}")
        # Simplest token overlap fallback
        q_tokens = set(query.lower().split())
        scored = []
        for j in candidate_jobs:
            desc_tokens = set(create_job_document_text(j).lower().split())
            overlap = len(q_tokens.intersection(desc_tokens))
            score = round(min(100.0, (overlap / max(1, len(q_tokens))) * 100), 1)
            j_copy = dict(j)
            j_copy["semantic_similarity"] = score
            scored.append((j_copy, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


def search_jobs_semantic(query="", top_k=20, filters=None):
    """
    Performs semantic search across the job database.
    
    Parameters:
      query (str): Natural language search query or candidate profile summary.
      top_k (int): Number of top results to return.
      filters (dict): Optional metadata filters (category, location, experience_level, job_type).
      
    Returns:
      list of dict: Job dictionaries, each with 'semantic_similarity' (0-100) added.
    """
    from job_database import get_all_jobs

    candidate_jobs = get_all_jobs(filters)
    if not candidate_jobs:
        return []

    clean_query = query.strip() if query else ""
    if not clean_query:
        # No query provided; return jobs with default similarity of 50.0
        results = []
        for j in candidate_jobs[:top_k]:
            j_copy = dict(j)
            j_copy["semantic_similarity"] = 50.0
            results.append(j_copy)
        return results

    model = get_embedding_model()
    index, indexed_ids = build_or_load_faiss_index()

    # If vector search is available and ready:
    if model is not None and index is not None and indexed_ids:
        try:
            # Create query embedding
            q_emb = model.encode([clean_query], convert_to_numpy=True, normalize_embeddings=True)
            q_emb = q_emb.astype(np.float32)

            # Search across all indexed jobs
            total_jobs = len(indexed_ids)
            search_k = min(total_jobs, max(top_k * 3, 50))
            scores, indices = index.search(q_emb, search_k)

            # Build a lookup for candidate jobs that match user filters
            allowed_ids = {j["id"] for j in candidate_jobs}
            jobs_by_id = {j["id"]: j for j in candidate_jobs}

            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0 or idx >= len(indexed_ids):
                    continue
                job_id = indexed_ids[idx]
                if job_id in allowed_ids:
                    job_copy = dict(jobs_by_id[job_id])
                    # Cosine similarity for normalized vectors is in [-1, 1], typically [0, 1] for text
                    sim_pct = round(max(0.0, float(score)) * 100, 1)
                    job_copy["semantic_similarity"] = sim_pct
                    results.append(job_copy)
                    if len(results) >= top_k:
                        break

            if results:
                return results

        except Exception as e:
            print(f"[SemanticSearch] FAISS search failed: {e}. Using TF-IDF fallback.")

    # Fallback path (either model/FAISS unavailable or exception occurred)
    fallback_results = tfidf_search_fallback(clean_query, candidate_jobs, top_k=top_k)
    return [item[0] for item in fallback_results]


def calculate_semantic_similarity(text_a, text_b):
    """
    Computes semantic similarity percentage (0 - 100) between two text strings.
    Used by the hybrid ranking algorithm to evaluate profile-to-job similarity.
    """
    if not text_a or not text_b:
        return 0.0

    model = get_embedding_model()
    if model is not None:
        try:
            embs = model.encode([text_a, text_b], convert_to_numpy=True, normalize_embeddings=True)
            # Dot product of normalized vectors = cosine similarity
            sim = float(np.dot(embs[0], embs[1]))
            # Bound between 0 and 100
            return round(max(0.0, min(1.0, sim)) * 100, 1)
        except Exception:
            pass

    # TF-IDF fallback
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        vec = TfidfVectorizer(stop_words="english", lowercase=True)
        m = vec.fit_transform([text_a, text_b])
        sim = float(cosine_similarity(m[0:1], m[1:2])[0][0])
        return round(max(0.0, min(1.0, sim)) * 100, 1)
    except Exception:
        # Token overlap fallback
        t_a = set(text_a.lower().split())
        t_b = set(text_b.lower().split())
        if not t_a or not t_b:
            return 0.0
        overlap = len(t_a.intersection(t_b))
        union = len(t_a.union(t_b))
        return round((overlap / union) * 100, 1)
