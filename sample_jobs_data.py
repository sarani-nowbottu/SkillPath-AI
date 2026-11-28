"""
sample_jobs_data.py - 130 Realistic Sample Internship & Entry-Level Job Listings
Structured across 10 distinct tech categories for SkillPath AI's Intelligent Job Matching System.
"""

JOB_CATEGORIES = [
    "Python Developer Intern",
    "AI/ML Intern",
    "Backend Developer Intern",
    "Data Analyst Intern",
    "Data Science Intern",
    "Generative AI Intern",
    "Software Engineer Intern",
    "Full Stack Developer Intern",
    "Cloud/DevOps Intern",
    "Machine Learning Intern"
]

LOCATIONS = ["Remote", "Bangalore", "Hyderabad", "Pune", "Gurgaon", "Mumbai", "Chennai", "Noida"]
JOB_TYPES = ["Full-time Internship", "Part-time Internship", "Remote Internship", "Co-op"]
EXPERIENCE_LEVELS = ["Internship", "Entry-Level", "Junior"]

# Template definitions for generating authentic job listings
CATEGORY_TEMPLATES = {
    "Python Developer Intern": {
        "titles": [
            "Python Developer Intern",
            "Python Automation Engineer Intern",
            "Junior Python Scripting Intern",
            "Python Backend & API Intern",
            "Python Data Engineering Intern"
        ],
        "req_pool": [
            ["Python", "OOP", "Data Structures", "Git"],
            ["Python", "Flask", "SQL", "REST APIs"],
            ["Python", "FastAPI", "SQLite", "JSON"],
            ["Python", "Pandas", "Automation", "File I/O"],
            ["Python", "Web Scraping", "BeautifulSoup", "Git"],
            ["Python", "Django", "PostgreSQL", "Unit Testing"],
            ["Python", "Scripting", "Linux Basics", "APIs"]
        ],
        "pref_pool": [
            ["Docker", "Celery", "Redis"],
            ["Pytest", "CI/CD", "AWS Basics"],
            ["SQLAlchemy", "Postman", "Swagger"],
            ["NumPy", "Data Cleaning", "Matplotlib"],
            ["Selenium", "AsyncIO", "GitHub Actions"]
        ],
        "desc_snippets": [
            "Join our developer team to build automation scripts, REST API endpoints, and clean data processing pipelines using Python 3 and modern development practices.",
            "Work alongside senior engineers to design and maintain Python backend modules, write comprehensive unit tests, and integrate third-party APIs.",
            "Assist in developing web crawlers, data transformation scripts, and lightweight microservices with Flask or FastAPI.",
            "Build internal tools and automation workflows using Python, working with SQLite/PostgreSQL databases and Git version control."
        ]
    },
    "AI/ML Intern": {
        "titles": [
            "AI/ML Research Intern",
            "Applied AI Engineer Intern",
            "AI Applications Intern",
            "Machine Learning Systems Intern",
            "Computer Vision & AI Intern"
        ],
        "req_pool": [
            ["Python", "Scikit-Learn", "Machine Learning", "NumPy"],
            ["Python", "Linear Algebra", "Pandas", "Data Preprocessing"],
            ["Python", "PyTorch", "Model Evaluation", "Git"],
            ["Python", "OpenCV", "Deep Learning", "CNN"],
            ["Python", "NLP", "Feature Engineering", "Statistics"]
        ],
        "pref_pool": [
            ["TensorFlow", "Hugging Face", "MLflow"],
            ["Docker", "FastAPI", "ONNX"],
            ["Weights & Biases", "Jupyter", "SQL"],
            ["CUDA", "Cloud GPU", "Streamlit"]
        ],
        "desc_snippets": [
            "Collaborate on training and benchmarking classical machine learning models, cleaning experimental datasets, and computing performance metrics (F1, ROC-AUC).",
            "Support the AI research group by implementing feature engineering pipelines, tuning hyperparameters, and testing vision or text models in PyTorch.",
            "Build end-to-end predictive prototypes, evaluate model drift, and assist in wrapping trained models into lightweight REST inference endpoints."
        ]
    },
    "Backend Developer Intern": {
        "titles": [
            "Backend Developer Intern",
            "Junior API Engineer Intern",
            "Node.js Backend Intern",
            "Go/Python Backend Intern",
            "Database & Backend Systems Intern"
        ],
        "req_pool": [
            ["Node.js", "Express.js", "REST APIs", "SQL"],
            ["Python", "Flask", "Relational Databases", "JSON"],
            ["Java", "Spring Boot", "OOP", "MySQL"],
            ["Python", "FastAPI", "Database Design", "Git"],
            ["Go", "RESTful Design", "PostgreSQL", "Data Modeling"]
        ],
        "pref_pool": [
            ["Redis", "Docker", "Authentication (JWT)", "Postman"],
            ["Microservices", "RabbitMQ", "Swagger"],
            ["SQL Indexing", "ACID Transactions", "CI/CD"],
            ["Kubernetes", "Linux", "gRPC"]
        ],
        "desc_snippets": [
            "Develop robust, secure server endpoints, design relational database schemas, and optimize SQL queries for low latency.",
            "Implement user authentication, session security, input validation, and role-based access control across core backend services.",
            "Write comprehensive API documentation with OpenAPI/Swagger and author unit tests to maintain backend reliability."
        ]
    },
    "Data Analyst Intern": {
        "titles": [
            "Data Analyst Intern",
            "Business Intelligence Intern",
            "Product Analytics Intern",
            "SQL & Reporting Analyst Intern",
            "Quantitative Operations Intern"
        ],
        "req_pool": [
            ["SQL", "Excel", "Data Visualization", "Communication"],
            ["SQL", "Python", "Pandas", "Matplotlib"],
            ["SQL", "Power BI", "Data Modeling", "Statistics"],
            ["SQL", "Tableau", "Dashboarding", "Reporting"],
            ["Python", "EDA", "Descriptive Statistics", "Seaborn"]
        ],
        "pref_pool": [
            ["PostgreSQL", "Snowflake", "ETL Basics"],
            ["Advanced Excel", "DAX", "Business Metrics"],
            ["Git", "Jupyter Notebooks", "Storytelling with Data"],
            ["A/B Testing", "Cohort Analysis", "Google Analytics"]
        ],
        "desc_snippets": [
            "Extract business data using complex SQL joins, CTEs, and window functions to build executive KPI reports and interactive dashboards.",
            "Perform exploratory data analysis on user engagement and conversion metrics, presenting actionable visual findings to cross-functional stakeholders.",
            "Clean messy datasets using Pandas and automate weekly reporting tasks with Python scripts and database views."
        ]
    },
    "Data Science Intern": {
        "titles": [
            "Data Science Intern",
            "Statistical Modeling Intern",
            "Junior Data Scientist",
            "Predictive Analytics Intern",
            "Algorithmic Data Science Intern"
        ],
        "req_pool": [
            ["Python", "Pandas", "Statistics", "Hypothesis Testing"],
            ["Python", "Scikit-Learn", "Regression", "Classification"],
            ["Python", "SQL", "Exploratory Data Analysis", "NumPy"],
            ["R / Python", "Probability", "Data Cleaning", "Feature Selection"]
        ],
        "pref_pool": [
            ["Matplotlib", "Seaborn", "Cross-Validation"],
            ["Statsmodels", "Time Series", "XGBoost"],
            ["Jupyter", "Git", "Streamlit", "Tableau"],
            ["SHAP", "Model Interpretability", "Docker"]
        ],
        "desc_snippets": [
            "Formulate mathematical models to predict churn, forecast sales, and conduct rigorous hypothesis testing across enterprise data.",
            "Engineer new domain features, evaluate cross-validation stability, and compare baseline statistical algorithms against tree-based ensembles.",
            "Translate messy multi-source data into clean modeling arrays and document validation findings in reproducible notebooks."
        ]
    },
    "Generative AI Intern": {
        "titles": [
            "Generative AI Engineer Intern",
            "LLM Applications Intern",
            "Prompt Engineering & GenAI Intern",
            "RAG Systems Intern",
            "AI Agent Development Intern"
        ],
        "req_pool": [
            ["Python", "LLMs", "Prompt Engineering", "APIs"],
            ["Python", "LangChain / LlamaIndex", "Vector Databases", "Embeddings"],
            ["Python", "Gemini API / OpenAI API", "JSON Schema", "Git"],
            ["Python", "RAG", "Text Processing", "FastAPI"],
            ["Python", "Model Context Protocol (MCP)", "Agents", "REST"]
        ],
        "pref_pool": [
            ["FAISS", "ChromaDB", "Semantic Search"],
            ["Evaluation (RAGAS)", "Fine-Tuning Basics", "Streamlit"],
            ["Pydantic", "Structured Outputs", "Docker"],
            ["Hugging Face", "Tokenization", "Sentence-Transformers"]
        ],
        "desc_snippets": [
            "Design, build, and evaluate retrieval-augmented generation (RAG) pipelines over technical documentation using vector embeddings and LLMs.",
            "Implement structured prompt templates, tool-calling agents, and MCP integrations using modern foundation model APIs.",
            "Evaluate response hallucination rates, implement guardrails and citation tracking, and build interactive UI prototypes for internal knowledge assistants."
        ]
    },
    "Software Engineer Intern": {
        "titles": [
            "Software Engineer Intern",
            "Software Development Intern (SDE)",
            "Junior Software Developer Intern",
            "Systems & Tools Intern",
            "Platform Engineering Intern"
        ],
        "req_pool": [
            ["Data Structures & Algorithms", "C++ / Java", "OOP", "Problem Solving"],
            ["Data Structures & Algorithms", "Python", "Git", "Debugging"],
            ["Computer Science Fundamentals", "Operating Systems", "Networking Basics", "C++"],
            ["Java", "OOP", "Unit Testing", "Version Control"]
        ],
        "pref_pool": [
            ["Linux CLI", "Multi-threading", "SQL", "Design Patterns"],
            ["Code Review", "CI/CD", "Docker", "Clean Code"],
            ["Memory Management", "STL", "GDB", "Agile"]
        ],
        "desc_snippets": [
            "Solve algorithmic challenges, write clean modular software components, and participate in peer code reviews on core software systems.",
            "Design and test object-oriented data structures, write thorough unit tests, and resolve edge-case bugs in production codebases.",
            "Collaborate within an agile engineering sprint cycle to deliver maintainable features backed by solid computer science fundamentals."
        ]
    },
    "Full Stack Developer Intern": {
        "titles": [
            "Full Stack Developer Intern",
            "Full-Stack Web Intern (MERN / Python)",
            "Web Applications Developer Intern",
            "Junior Full-Stack Engineer Intern",
            "Frontend-Backend Integration Intern"
        ],
        "req_pool": [
            ["JavaScript", "React.js", "Node.js", "HTML5 & CSS3"],
            ["Python", "Flask", "HTML5 & CSS3", "JavaScript", "SQL"],
            ["JavaScript", "TypeScript", "React", "Express", "MongoDB"],
            ["HTML & CSS", "JavaScript Core", "REST APIs", "Git", "Relational Databases"]
        ],
        "pref_pool": [
            ["Tailwind CSS", "Redux", "Docker", "PostgreSQL"],
            ["Next.js", "JWT Authentication", "Responsive Design", "Postman"],
            ["Vercel", "Render", "Cloud Deployment", "Jest"]
        ],
        "desc_snippets": [
            "Build responsive client-side web interfaces and connect them to scalable server REST APIs with robust relational/NoSQL persistence.",
            "Implement interactive UI components, state management, form validation, and session authentication across end-to-end web apps.",
            "Collaborate on both frontend visual polish and backend database schema optimization, ensuring accessible and responsive user experiences."
        ]
    },
    "Cloud/DevOps Intern": {
        "titles": [
            "Cloud & DevOps Intern",
            "Site Reliability Engineering (SRE) Intern",
            "Infrastructure Automation Intern",
            "Cloud Platform Intern",
            "CI/CD & Deployment Intern"
        ],
        "req_pool": [
            ["Linux CLI", "Bash Scripting", "Git", "Networking Basics"],
            ["Docker", "Containerization", "Linux", "Python Basics"],
            ["Cloud Fundamentals (AWS/GCP/Azure)", "Linux", "Git", "CI/CD"],
            ["Kubernetes Basics", "Docker", "Shell Scripting", "Monitoring"]
        ],
        "pref_pool": [
            ["Terraform", "GitHub Actions", "Nginx", "Prometheus"],
            ["YAML", "AWS EC2/S3", "Security Groups", "Ansible"],
            ["Grafana", "Log Analysis", "Python Automation"]
        ],
        "desc_snippets": [
            "Containerize existing web services with Docker, write automated build pipelines using GitHub Actions, and monitor system health.",
            "Manage cloud virtual machine configurations, deploy reverse proxies (Nginx), and configure firewall rules and HTTPS certificates.",
            "Automate infrastructure provisioning using basic Terraform scripts and support platform resilience across distributed services."
        ]
    },
    "Machine Learning Intern": {
        "titles": [
            "Machine Learning Engineer Intern",
            "ML Modeling & Evaluation Intern",
            "Deep Learning Systems Intern",
            "ML Pipeline & Training Intern",
            "NLP & Machine Learning Intern"
        ],
        "req_pool": [
            ["Python", "Scikit-Learn", "Pandas", "NumPy", "ML Algorithms"],
            ["Python", "PyTorch / TensorFlow", "Neural Networks", "Calculus/Linear Algebra"],
            ["Python", "Data Cleaning", "Model Evaluation (ROC, Precision-Recall)", "Git"],
            ["Python", "Feature Engineering", "Gradient Boosting (XGBoost/LightGBM)", "SQL"]
        ],
        "pref_pool": [
            ["Hyperparameter Tuning", "GridSearchCV", "FastAPI", "Docker"],
            ["MLflow", "Weights & Biases", "Matplotlib", "Seaborn"],
            ["ONNX", "Hugging Face", "GPU Training"]
        ],
        "desc_snippets": [
            "Train and benchmark supervised learning models (Random Forest, Gradient Boosting, Ridge Regression) for tabular business predictions.",
            "Preprocess large unstructured datasets, prevent target data leakage, and establish cross-validation splits for reproducible experiments.",
            "Package trained machine learning models into lightweight prediction services and document model performance trade-offs."
        ]
    }
}

COMPANY_NAMES = [
    "NovaTech Cloud Labs [Demo]", "DataForge Systems [Demo]", "Aura AI Research [Demo]",
    "QuantumLogic Technologies [Demo]", "Apex Software Solutions [Demo]", "Starlight Digital [Demo]",
    "Horizon Analytics Group [Demo]", "CyberPulse Networks [Demo]", "InnoSphere Labs [Demo]",
    "NextGen Infotech [Demo]", "Crestline Software [Demo]", "Vanguard AI Labs [Demo]",
    "BlueShift Systems [Demo]", "OmniData Intelligence [Demo]", "Velocity Code Labs [Demo]",
    "Synapse AI Solutions [Demo]", "Pinnacle Software Group [Demo]", "CloudMatrix Technologies [Demo]"
]

def generate_sample_jobs():
    """Generates 130 realistic, structured sample internship listings."""
    jobs = []
    job_counter = 100

    for cat_idx, category in enumerate(JOB_CATEGORIES):
        cat_info = CATEGORY_TEMPLATES[category]
        titles = cat_info["titles"]
        req_pools = cat_info["req_pool"]
        pref_pools = cat_info["pref_pool"]
        snippets = cat_info["desc_snippets"]

        # Generate 13 jobs per category = 130 jobs total
        for i in range(13):
            job_counter += 1
            job_id = f"JOB-{category[:3].upper()}-{job_counter}"
            title = titles[i % len(titles)]
            company = COMPANY_NAMES[(cat_idx * 3 + i) % len(COMPANY_NAMES)]
            req_skills = req_pools[i % len(req_pools)]
            pref_skills = pref_pools[i % len(pref_pools)]
            location = LOCATIONS[(cat_idx + i) % len(LOCATIONS)]
            job_type = JOB_TYPES[(cat_idx * 2 + i) % len(JOB_TYPES)]
            exp_level = EXPERIENCE_LEVELS[i % len(EXPERIENCE_LEVELS)]
            desc_snippet = snippets[i % len(snippets)]

            full_description = (
                f"{desc_snippet} As a {title} at {company}, you will gain hands-on production experience, "
                f"work with modern tech stacks ({', '.join(req_skills[:3])}), and collaborate with senior mentors. "
                f"Location is {location} ({job_type}). Required: {', '.join(req_skills)}. Preferred: {', '.join(pref_skills)}."
            )

            jobs.append({
                "job_id": job_id,
                "title": title,
                "company": company,
                "description": full_description,
                "required_skills": req_skills,
                "preferred_skills": pref_skills,
                "experience_level": exp_level,
                "location": location,
                "job_type": job_type,
                "category": category,
                "application_url": f"https://example.com/demo-careers/{job_id.lower()}",
                "source": "SkillPath Demo Network",
                "date_added": f"2026-11-{10 + (i % 15):02d}"
            })

    return jobs

if __name__ == "__main__":
    sample_jobs = generate_sample_jobs()
    print(f"Generated {len(sample_jobs)} sample jobs across {len(JOB_CATEGORIES)} categories.")
    print("Sample job 1:", sample_jobs[0]["title"], "at", sample_jobs[0]["company"])
