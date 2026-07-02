#!/usr/bin/env python3
"""
setup_hospital_db.py
Initializes the SQLite database (hospital_secure.db) with role-based access tables
and medical domain schemas.
"""

import sqlite3
import os

DB_FILENAME = "hospital_secure.db"


def create_schema(db_conn):
    cursor = db_conn.cursor()

    # Enable foreign key enforcement in SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Core Authentication & RBAC Tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            role_id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name TEXT UNIQUE NOT NULL,
            description TEXT
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_roles (
            user_id INTEGER NOT NULL,
            role_id INTEGER NOT NULL,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, role_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE
        );
    """)

    # 2. Medical Personnel & Demographics Tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            specialty TEXT NOT NULL,
            department TEXT NOT NULL,
            room_number TEXT NOT NULL,
            license_number TEXT UNIQUE NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            date_of_birth DATE NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT NOT NULL,
            blood_type TEXT,
            emergency_contact TEXT,
            insurance_provider TEXT,
            insurance_policy_num TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
        );
    """)

    # 3. Clinical Workflow Tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TIMESTAMP NOT NULL,
            status TEXT DEFAULT 'Scheduled',
            reason_for_visit TEXT NOT NULL,
            created_by_user_id INTEGER,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE CASCADE,
            FOREIGN KEY (created_by_user_id) REFERENCES users(user_id) ON DELETE SET NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medical_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_id INTEGER,
            visit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            symptoms TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            treatment_plan TEXT,
            prescribed_medications TEXT,
            notes TEXT,
            is_confidential BOOLEAN DEFAULT 1,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
            FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id) ON DELETE SET NULL
        );
    """)

    # Performance and lookup indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_appointments_doctor ON appointments(doctor_id, appointment_date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_medical_records_patient ON medical_records(patient_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_roles_lookup ON user_roles(user_id, role_id);")

    db_conn.commit()


def main():
    if os.path.exists(DB_FILENAME):
        os.remove(DB_FILENAME)
        print(f"Removed existing database file: {DB_FILENAME}")

    db_conn = sqlite3.connect(DB_FILENAME)
    try:
        create_schema(db_conn)
        print(f"Successfully initialized schema in '{DB_FILENAME}'.")
        print("Tables created: roles, users, user_roles, doctors, patients, appointments, medical_records.")
    except Exception as e:
        print(f"Database setup failed: {e}")
    finally:
        db_conn.close()


if __name__ == "__main__":
    main()
