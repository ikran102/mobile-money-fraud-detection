
import sqlite3
import uuid

from pathlib import Path
from contextlib import contextmanager


# DATABASE CONFIGURATION

DATABASE = Path(__file__).resolve().parent / "transactions.db"


# DATABASE CONNECTION

def get_connection():

    connection = sqlite3.connect(DATABASE, timeout=10)

    connection.row_factory = sqlite3.Row

    return connection


@contextmanager
def database_connection():

    connection = get_connection()

    try:

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# CREATE AND UPGRADE DATABASE

def create_table():

    with database_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_ref TEXT UNIQUE,
                amount REAL NOT NULL,
                frequency INTEGER NOT NULL,
                new_recipient INTEGER NOT NULL,
                fraud_probability REAL NOT NULL,
                risk TEXT NOT NULL,
                investigation_status TEXT DEFAULT 'Pending',
                investigation_notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check existing database columns

        columns = connection.execute(
            "PRAGMA table_info(transactions)"
        ).fetchall()

        existing_columns = [
            column["name"] for column in columns
        ]

        # Upgrade existing database safely

        if "transaction_ref" not in existing_columns:

            connection.execute("""
                ALTER TABLE transactions
                ADD COLUMN transaction_ref TEXT
            """)

        if "investigation_status" not in existing_columns:

            connection.execute("""
                ALTER TABLE transactions
                ADD COLUMN investigation_status
                TEXT DEFAULT 'Pending'
            """)

            connection.execute("""
                UPDATE transactions
                SET investigation_status = 'Not Required'
                WHERE risk = 'Normal'
            """)

        if "investigation_notes" not in existing_columns:

            connection.execute("""
                ALTER TABLE transactions
                ADD COLUMN investigation_notes
                TEXT DEFAULT ''
            """)

        # Assign references to older transactions

        old_transactions = connection.execute("""
            SELECT id FROM transactions
            WHERE transaction_ref IS NULL
            OR transaction_ref = ''
        """).fetchall()

        for transaction in old_transactions:

            reference = generate_reference()

            connection.execute("""
                UPDATE transactions
                SET transaction_ref = ?
                WHERE id = ?
            """, (
                reference,
                transaction["id"]
            ))

        # Improve database search performance

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_transaction_ref
            ON transactions(transaction_ref)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_transaction_risk
            ON transactions(risk)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_investigation_status
            ON transactions(investigation_status)
        """)


# GENERATE UNIQUE TRANSACTION REFERENCE

def generate_reference():

    return "FG-" + uuid.uuid4().hex.upper()


# SAVE TRANSACTION

def save_transaction(
    amount,
    frequency,
    new_recipient,
    probability,
    risk
):

    reference = generate_reference()

    if risk == "Normal":

        investigation_status = "Not Required"

    else:

        investigation_status = "Pending"

    with database_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO transactions (
                transaction_ref,
                amount,
                frequency,
                new_recipient,
                fraud_probability,
                risk,
                investigation_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            reference,
            float(amount),
            int(frequency),
            int(new_recipient),
            float(probability),
            risk,
            investigation_status
        ))

        return cursor.lastrowid


# RETRIEVE ALL TRANSACTIONS

def get_transactions():

    with database_connection() as connection:

        transactions = connection.execute("""
            SELECT *
            FROM transactions
            ORDER BY id DESC
        """).fetchall()

        return transactions


# RETRIEVE ONE TRANSACTION

def get_transaction(transaction_id):

    with database_connection() as connection:

        transaction = connection.execute("""
            SELECT *
            FROM transactions
            WHERE id = ?
        """, (
            transaction_id,
        )).fetchone()

        return transaction


# RETRIEVE FRAUD ALERTS

def get_fraud_alerts():

    with database_connection() as connection:

        alerts = connection.execute("""
            SELECT *
            FROM transactions
            WHERE risk IN ('Suspicious', 'High Risk')
            ORDER BY id DESC
        """).fetchall()

        return alerts


# UPDATE INVESTIGATION STATUS

def update_investigation(
    transaction_id,
    status,
    notes=""
):

    allowed_statuses = [
        "Pending",
        "Under Investigation",
        "Resolved",
        "False Positive"
    ]

    if status not in allowed_statuses:

        raise ValueError(
            "Invalid investigation status."
        )

    with database_connection() as connection:

        cursor = connection.execute("""
            UPDATE transactions
            SET investigation_status = ?,
                investigation_notes = ?
            WHERE id = ?
            AND risk IN ('Suspicious', 'High Risk')
        """, (
            status,
            notes,
            transaction_id
        ))

        return cursor.rowcount > 0


# DATABASE STATISTICS

def get_database_statistics():

    with database_connection() as connection:

        statistics = connection.execute("""
            SELECT
                COUNT(*) AS total_transactions,

                COALESCE(SUM(
                    CASE WHEN risk = 'Normal'
                    THEN 1 ELSE 0 END
                ), 0) AS normal_transactions,

                COALESCE(SUM(
                    CASE WHEN risk = 'Suspicious'
                    THEN 1 ELSE 0 END
                ), 0) AS suspicious_transactions,

                COALESCE(SUM(
                    CASE WHEN risk = 'High Risk'
                    THEN 1 ELSE 0 END
                ), 0) AS high_risk_transactions,

                COALESCE(SUM(amount), 0)
                    AS total_transaction_value,

                COALESCE(SUM(
                    CASE WHEN risk = 'High Risk'
                    THEN amount ELSE 0 END
                ), 0) AS high_risk_transaction_value,

                COALESCE(SUM(
                    CASE WHEN investigation_status = 'Pending'
                    THEN 1 ELSE 0 END
                ), 0) AS pending_investigations,

                COALESCE(SUM(
                    CASE WHEN investigation_status = 'Resolved'
                    THEN 1 ELSE 0 END
                ), 0) AS resolved_investigations

            FROM transactions
        """).fetchone()

        return dict(statistics)


# RETRIEVE DAILY TRANSACTION TRENDS

def get_transaction_trends():

    with database_connection() as connection:

        trends = connection.execute("""
            SELECT
                DATE(created_at) AS transaction_date,

                COUNT(*) AS total_transactions,

                SUM(
                    CASE WHEN risk = 'Normal'
                    THEN 1 ELSE 0 END
                ) AS normal,

                SUM(
                    CASE WHEN risk = 'Suspicious'
                    THEN 1 ELSE 0 END
                ) AS suspicious,

                SUM(
                    CASE WHEN risk = 'High Risk'
                    THEN 1 ELSE 0 END
                ) AS high_risk

            FROM transactions

            GROUP BY DATE(created_at)

            ORDER BY transaction_date ASC
        """).fetchall()

        return [dict(row) for row in trends]


# DATABASE TEST

if __name__ == "__main__":

    create_table()

    print("FraudGuard database successfully initialised.")

    print("\nDatabase Statistics:")

    statistics = get_database_statistics()

    for key, value in statistics.items():

        print(f"{key}: {value}")
