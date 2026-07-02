#!/usr/bin/env python3
"""
insert_mock_data.py
Populates hospital_secure.db with realistic test accounts, 50+ patients,
clinical appointments, and confidential medical records.
"""

import sqlite3
import hashlib
from datetime import datetime, timedelta

DB_FILENAME = "hospital_secure.db"


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def seed_database(db_conn):
    cursor = db_conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Insert System Roles
    roles_data = [
        ("Admin", "Full system administration and security audit privileges."),
        ("Doctor", "Clinical access: view/create medical records and appointments."),
        ("Receptionist", "Front desk: manage patient scheduling and registration. No clinical access."),
        ("Patient", "Portal access: view own appointments and personal clinical history.")
    ]
    cursor.executemany("INSERT INTO roles (role_name, description) VALUES (?, ?);", roles_data)

    cursor.execute("SELECT role_name, role_id FROM roles;")
    role_map = dict(cursor.fetchall())

    # 2. Insert Staff Accounts & Assign Roles
    default_pw_hash = hash_password("HospitalSecure2026!")

    staff_accounts = [
        ("admin_sarah", "Sarah Jenkins (IT Director)", "s.jenkins@hospital.org", "Admin"),
        ("dr_vance", "Dr. Elena Vance", "e.vance@hospital.org", "Doctor"),
        ("dr_patel", "Dr. Rajesh Patel", "r.patel@hospital.org", "Doctor"),
        ("dr_chen", "Dr. Marcus Chen", "m.chen@hospital.org", "Doctor"),
        ("dr_miller", "Dr. Sophia Miller", "s.miller@hospital.org", "Doctor"),
        ("dr_adams", "Dr. James Adams", "j.adams@hospital.org", "Doctor"),
        ("reception_mark", "Mark Jenkins", "m.jenkins@hospital.org", "Receptionist"),
        ("reception_claire", "Claire Dupont", "c.dupont@hospital.org", "Receptionist"),
    ]

    user_ids = {}
    for uname, fname, email, role_name in staff_accounts:
        cursor.execute(
            "INSERT INTO users (username, password_hash, full_name, email) VALUES (?, ?, ?, ?);",
            (uname, default_pw_hash, fname, email)
        )
        uid = cursor.lastrowid
        user_ids[uname] = uid
        cursor.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?);", (uid, role_map[role_name]))

    # 3. Insert Doctors Profiles
    doctors_data = [
        (user_ids["dr_vance"], "Cardiology", "Cardiovascular Center", "Suite 402", "LIC-CA-88392"),
        (user_ids["dr_patel"], "Neurology", "Neuroscience Dept", "Suite 310", "LIC-NE-44921"),
        (user_ids["dr_chen"], "Pediatrics", "Childrens Wing", "Room 105", "LIC-PE-11029"),
        (user_ids["dr_miller"], "Oncology", "Cancer Care Unit", "Suite 512", "LIC-ON-99382"),
        (user_ids["dr_adams"], "Orthopedics", "Surgical Pavilion", "Room 208", "LIC-OR-77210")
    ]
    cursor.executemany("""
        INSERT INTO doctors (user_id, specialty, department, room_number, license_number)
        VALUES (?, ?, ?, ?, ?);
    """, doctors_data)

    cursor.execute("SELECT user_id, doctor_id FROM doctors;")
    doc_map = dict(cursor.fetchall())

    # 4. Generate 52 Realistic Patients
    first_names = ["Alice", "Robert", "Charlie", "Diana", "Edward", "Fiona", "George", "Hannah", "Ian", "Julia",
                   "Kevin", "Laura", "Michael", "Nina", "Oliver", "Paula", "Quentin", "Rachel", "Samuel", "Tina",
                   "Victor", "Wendy", "Xavier", "Yvonne", "Zachary", "Arthur", "Beatrice", "Clarence", "Dorothy", "Edgar",
                   "Florence", "Gordon", "Hazel", "Irving", "Josephine", "Kenneth", "Lillian", "Marshall", "Nora", "Orson",
                   "Penelope", "Raymond", "Sylvia", "Theodore", "Ursula", "Vincent", "Wilma", "Harrison", "Gloria", "Franklin", "Evelyn", "David"]
    last_names = ["Montgomery", "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez",
                  "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson",
                  "Martin", "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis",
                  "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill",
                  "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts", "Phillips"]

    blood_types = ["O+", "A+", "B+", "AB+", "O-", "A-", "B-", "AB-"]
    insurances = ["BlueCross Health", "Aetna Life", "Medicare Direct", "United Healthcare", "Kaiser Foundation"]

    patient_ids = []
    base_dob = datetime(1965, 3, 15)

    for idx in range(52):
        fn = first_names[idx % len(first_names)]
        ln = last_names[idx % len(last_names)] + (f"-{idx}" if idx > 25 else "")
        dob = (base_dob + timedelta(days=idx * 215)).strftime("%Y-%m-%d")
        gender = "Female" if idx % 2 == 0 else "Male"
        phone = f"555-01{idx:02d}"
        btype = blood_types[idx % len(blood_types)]
        ins = insurances[idx % len(insurances)]
        policy = f"POL-{88200 + idx}"

        portal_uid = None
        if idx < 5:
            p_user = f"patient_{fn.lower()}"
            cursor.execute(
                "INSERT INTO users (username, password_hash, full_name, email) VALUES (?, ?, ?, ?);",
                (p_user, default_pw_hash, f"{fn} {ln}", f"{fn.lower()}.{idx}@patientportal.com")
            )
            portal_uid = cursor.lastrowid
            cursor.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?);", (portal_uid, role_map["Patient"]))

        cursor.execute("""
            INSERT INTO patients (user_id, first_name, last_name, date_of_birth, gender, phone, blood_type, emergency_contact, insurance_provider, insurance_policy_num)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (portal_uid, fn, ln, dob, gender, phone, btype, f"Contact {ln} (555-99{idx:02d})", ins, policy))
        patient_ids.append(cursor.lastrowid)

    # 5. Insert Appointments & Medical Records
    receptionist_uids = [user_ids["reception_mark"], user_ids["reception_claire"]]
    doctor_uids = [user_ids["dr_vance"], user_ids["dr_patel"], user_ids["dr_chen"], user_ids["dr_miller"], user_ids["dr_adams"]]

    reasons = [
        ("Arrhythmia screening & high blood pressure follow-up", "Cardiology", "Persistent elevated systolic pressure (148/92). Occasional palpitations during exercise.", "Essential Hypertension", "Lisino-plus 10mg daily. Sodium restricted diet."),
        ("Severe chronic migraine with visual aura", "Neurology", "Patient reports throbbing frontal headaches lasting 18+ hours, photophobia.", "Chronic Migraine with Aura", "Sumatriptan 50mg onset. MRI scheduled."),
        ("Annual pediatric wellness evaluation", "Pediatrics", "Standard development check. Mild seasonal asthmatic wheeze noted on auscultation.", "Mild Allergic Rhinitis", "Albuterol inhaler PRN."),
        ("Post-chemotherapy blood panel check", "Oncology", "Reviewing WBC count following cycle 3. Patient reports fatigue and mild nausea.", "Remission phase monitoring", "Ondansetron 4mg PRN. Continue rest protocol."),
        ("Acute left knee pain after sports trauma", "Orthopedics", "Swelling and joint instability along ACL line. Positive anterior drawer test.", "Grade II ACL Sprain", "Physical therapy 3x weekly. Ibuprofen 600mg.")
    ]

    today = datetime.now()
    records_inserted = 0

    for idx, p_id in enumerate(patient_ids):
        doc_uid = doctor_uids[idx % len(doctor_uids)]
        doc_id = doc_map[doc_uid]
        rec_uid = receptionist_uids[idx % len(receptionist_uids)]
        reason_text, dept, symptoms, diag, rx = reasons[idx % len(reasons)]

        app_date = (today - timedelta(days=(52 - idx) * 3)).strftime("%Y-%m-%d %H:00:00")
        status = "Completed" if idx < 42 else "Scheduled"

        cursor.execute("""
            INSERT INTO appointments (patient_id, doctor_id, appointment_date, status, reason_for_visit, created_by_user_id)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (p_id, doc_id, app_date, status, reason_text, rec_uid))
        app_id = cursor.lastrowid

        if status == "Completed":
            cursor.execute("""
                INSERT INTO medical_records (patient_id, doctor_id, appointment_id, visit_date, symptoms, diagnosis, treatment_plan, prescribed_medications)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """, (p_id, doc_id, app_id, app_date, symptoms, diag, f"Rest and monitor in {dept}.", rx))
            records_inserted += 1

    db_conn.commit()
    print(f"Successfully seeded database:")
    print(f"  - Roles: {len(roles_data)}")
    print(f"  - Staff Accounts: {len(staff_accounts)} (Default Password: HospitalSecure2026!)")
    print(f"  - Patients: {len(patient_ids)}")
    print(f"  - Medical Records: {records_inserted}")


def main():
    db_conn = sqlite3.connect(DB_FILENAME)
    try:
        seed_database(db_conn)
    except Exception as e:
        print(f"Seeding error: {e}")
    finally:
        db_conn.close()


if __name__ == "__main__":
    main()
