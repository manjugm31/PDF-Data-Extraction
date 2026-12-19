
import sqlite3

DB_NAME = "data.db"


# 1. Connect to SQLite database
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# 2. Create database tables
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            policy_number TEXT UNIQUE NOT NULL,
            date_of_birth TEXT,
            email TEXT,
            phone TEXT,
            address TEXT,
            premium REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS service_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            request_type TEXT,
            request_details TEXT,
            FOREIGN KEY (application_id)
                REFERENCES applications(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


# 3. Save Form 1 customer information
def save_application(data):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO applications (
            customer_name,
            policy_number,
            date_of_birth,
            email,
            phone,
            address,
            premium
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data["customer_name"],
        data["policy_number"],
        data["date_of_birth"],
        data["email"],
        data["phone"],
        data["address"],
        float(data["premium"]) if data["premium"] else None
    ))

    application_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return application_id


# 4. Retrieve one customer using ID
def get_application(application_id):
    conn = get_connection()

    record = conn.execute("""
        SELECT *
        FROM applications
        WHERE id = ?
    """, (application_id,)).fetchone()

    conn.close()

    return record


# 5. Save Form 2 information
def save_service_request(application_id, request_type, details):
    conn = get_connection()

    conn.execute("""
        INSERT INTO service_requests (
            application_id,
            request_type,
            request_details
        )
        VALUES (?, ?, ?)
    """, (application_id, request_type, details))

    conn.commit()
    conn.close()


# 6. Retrieve all customer applications
def get_all_applications():
    conn = get_connection()

    records = conn.execute("""
        SELECT *
        FROM applications
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return records


# 7. Retrieve Form 2 history for a customer
def get_service_requests(application_id):
    conn = get_connection()

    records = conn.execute("""
        SELECT *
        FROM service_requests
        WHERE application_id = ?
        ORDER BY id DESC
    """, (application_id,)).fetchall()

    conn.close()

    return records
