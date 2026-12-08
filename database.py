import os
import sqlite3

DATABASE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "learners.db")


def connect_database():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialise_database():
    connection = connect_database()
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS learners (
                learner_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                programme TEXT NOT NULL,
                quiz_mark INTEGER NOT NULL,
                learner_type TEXT NOT NULL,
                registered_on TEXT NOT NULL
            )
        """)
        connection.commit()
    finally:
        connection.close()


def add_learner(learner):
    connection = connect_database()
    try:
        connection.execute("""
            INSERT OR IGNORE INTO learners
            (learner_id, name, programme, quiz_mark, learner_type, registered_on)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (learner.learner_id, learner.name, learner.programme, learner.mark,
              learner.learner_type, learner.registered_on.isoformat()))
        connection.commit()
        return connection.total_changes
    except sqlite3.DatabaseError:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_all_learners():
    connection = connect_database()
    try:
        rows = connection.execute("SELECT * FROM learners ORDER BY learner_id").fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def find_learner(learner_id):
    connection = connect_database()
    try:
        row = connection.execute(
            "SELECT * FROM learners WHERE learner_id = ?", (learner_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        connection.close()


def update_quiz_mark(learner_id, quiz_mark):
    connection = connect_database()
    try:
        cursor = connection.execute(
            "UPDATE learners SET quiz_mark = ? WHERE learner_id = ?",
            (quiz_mark, learner_id)
        )
        connection.commit()
        return cursor.rowcount
    except sqlite3.DatabaseError:
        connection.rollback()
        raise
    finally:
        connection.close()


def delete_learner(learner_id):
    connection = connect_database()
    try:
        cursor = connection.execute(
            "DELETE FROM learners WHERE learner_id = ?", (learner_id,)
        )
        connection.commit()
        return cursor.rowcount
    except sqlite3.DatabaseError:
        connection.rollback()
        raise
    finally:
        connection.close()


def import_valid_learners(learners):
    connection = connect_database()
    try:
        for learner in learners:
            connection.execute("""
                INSERT OR IGNORE INTO learners
                (learner_id, name, programme, quiz_mark, learner_type, registered_on)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (learner.learner_id, learner.name, learner.programme, learner.mark,
                  learner.learner_type, learner.registered_on.isoformat()))
        connection.commit()
    except sqlite3.DatabaseError:
        connection.rollback()
        raise
    finally:
        connection.close()


def intentional_failed_transaction_demo():
    """Create an invalid duplicate transaction and roll it back safely."""
    connection = connect_database()
    try:
        connection.execute("BEGIN")
        connection.execute("DELETE FROM learners WHERE learner_id = 'DOES-NOT-EXIST'")
        raise sqlite3.DatabaseError("Intentional test: transaction aborted")
    except sqlite3.DatabaseError:
        connection.rollback()
        return "Rollback completed"
    finally:
        connection.close()
