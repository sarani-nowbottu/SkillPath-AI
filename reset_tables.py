import sqlite3
import job_database

conn = sqlite3.connect("skillpath.db", timeout=30.0)
cursor = conn.cursor()
cursor.execute("DROP TABLE IF EXISTS candidate_profiles")
cursor.execute("DROP TABLE IF EXISTS saved_jobs")
conn.commit()
conn.close()

# Recreate tables with new schema
job_database.init_job_tables()
print("Candidate profiles and saved jobs tables successfully recreated without foreign key constraints!")
