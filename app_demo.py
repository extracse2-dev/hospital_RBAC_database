#!/usr/bin/env python3
"""
app_demo.py
Demonstrates the secure hospital database system in action.
Simulates authentication and attempts clinical operations across different user roles.
"""

import sqlite3
from rbac_security import RBACManager

DB_FILENAME = "hospital_secure.db"


def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def run_demo():
    db_conn = sqlite3.connect(DB_FILENAME)
    rbac = RBACManager(db_conn)

    print_header("HOSPITAL RBAC SECURITY SYSTEM - LIVE VERIFICATION DEMO")

    # SCENARIO 1: Doctor Login & Medical Record Access (SHOULD SUCCEED)
    print("\n[SCENARIO 1] Authenticating Doctor Account...")
    try:
        doc_session = rbac.authenticate("dr_vance", "HospitalSecure2026!")
        print(f"✔ Authenticated as: {doc_session.full_name} | Assigned Roles: {doc_session.roles}")

        print("\nAttempting: Doctor requesting SELECT on table 'medical_records'...")
        query = """
            SELECT m.record_id, p.first_name || ' ' || p.last_name AS patient_name, m.diagnosis, m.prescribed_medications
            FROM medical_records m
            JOIN patients p ON m.patient_id = p.patient_id
            WHERE m.doctor_id = (SELECT doctor_id FROM doctors WHERE user_id = ?)
            LIMIT 3;
        """
        rows, desc = rbac.execute_secure_query(doc_session, "medical_records", "SELECT", query, (doc_session.user_id,))
        
        print("✔ ACCESS GRANTED! Retrieved clinical patient records:")
        for r in rows:
            print(f"   [Record #{r[0]}] Patient: {r[1]:<20} | Diagnosis: {r[2]:<26} | Rx: {r[3]}")

    except PermissionError as pe:
        print(f"✖ ACCESS DENIED: {pe}")

    # SCENARIO 2: Receptionist Attempting Clinical Record Access (SHOULD BE BLOCKED)
    print_header("SCENARIO 2: Front Desk Attempting Clinical Access")
    print("[SCENARIO 2] Authenticating Receptionist Account...")
    try:
        rec_session = rbac.authenticate("reception_mark", "HospitalSecure2026!")
        print(f"✔ Authenticated as: {rec_session.full_name} | Assigned Roles: {rec_session.roles}")

        print("\nAttempting: Receptionist requesting SELECT on table 'medical_records'...")
        forbidden_query = "SELECT record_id, diagnosis FROM medical_records LIMIT 5;"
        
        rbac.execute_secure_query(rec_session, "medical_records", "SELECT", forbidden_query)
        print("✖ SECURITY ALERT: Query unexpectedly succeeded!")

    except PermissionError as pe:
        print(f"✔ ACCESS INTERCEPTED BY RBAC ENGINE:\n   -> {pe}")

    # SCENARIO 3: Receptionist Scheduling Appointment (SHOULD SUCCEED)
    print_header("SCENARIO 3: Receptionist Managing Front Desk Scheduling")
    try:
        print("Attempting: Receptionist requesting SELECT & INSERT on table 'appointments'...")
        query_apps = """
            SELECT a.appointment_id, p.first_name || ' ' || p.last_name, a.appointment_date, a.reason_for_visit
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.status = 'Scheduled'
            LIMIT 3;
        """
        apps, _ = rbac.execute_secure_query(rec_session, "appointments", "SELECT", query_apps)
        print("✔ ACCESS GRANTED! Current Front Desk Appointment Queue:")
        for a in apps:
            print(f"   [Appt #{a[0]}] Patient: {a[1]:<20} | Time: {a[2]} | Reason: {a[3][:35]}...")

    except PermissionError as pe:
        print(f"✖ ACCESS DENIED: {pe}")

    print_header("DEMONSTRATION COMPLETE - RBAC POLICIES ENFORCED EFFECTIVELY")
    db_conn.close()


if __name__ == "__main__":
    run_demo()
