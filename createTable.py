import sqlite3
import csv


conn = sqlite3.connect("learners.db")
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS learners")
cur.execute("""
               CREATE TABLE learners(
               learner_id TEXT PRIMARY KEY,
               name TEXT NOT NULL,
               programme TEXT NOT NULL,
               quiz_mark TEXT,
               learner_type TEXT NOT NULL,
               registered_on TEXT NOT NULL
               )
""")

learners = []

with open("learners.csv", "r", encoding="utf-8", newline="") as csv_file:
    reader = csv.DictReader(csv_file)

    for row in reader:
        learner = (
            row["learner_id"].strip(),
            row["name"].strip(),
            row["programme"].strip(),
            row["quiz_mark"].strip(),
            row["learner_type"].strip(),
            row["registered_on"].strip()
        )
        learners.append(learner)

cur.executemany("""
INSERT INTO learners
(learner_id, name, programme, quiz_mark, learner_type, registered_on)
VALUES (?, ?, ?, ?, ?, ?)
""", learners)

conn.commit()
conn.close()
