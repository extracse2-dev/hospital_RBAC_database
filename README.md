# Design and Implementation of a Secure Online Hospital Database Management System with Role-Based Access Control (RBAC)

**Course:** University Database Systems / Information Security Laboratory  
**Database Engine:** SQLite 3 (hospital_secure.db)  
**Language:** Python 3.8+ (Standard Library: sqlite3, hashlib, datetime)

---

## 1. Project Overview

In healthcare database environments, patient confidentiality and data integrity are protected by strict regulatory standards (such as HIPAA). A flat permissions model where every authenticated staff member has unrestricted access to hospital records poses severe privacy risks. 

This project implements a **Secure Hospital Database Management System** utilizing **Role-Based Access Control (RBAC)**. Rather than assigning permissions to individual user accounts directly, access rights are linked to defined operational roles (**Admin**, **Doctor**, **Receptionist**, **Patient**). Users are assigned one or more roles, ensuring the principle of least privilege across medical records, scheduling, and personnel management.

---

## 2. System Role Hierarchy & Permissions Matrix

| Table / Domain | Admin | Doctor | Receptionist | Patient |
| :--- | :---: | :---: | :---: | :---: |
| **users / roles** | Read / Write | Read (Self) | Read (Self) | Read (Self) |
| **doctors** | Read / Write | Read All | Read All | Read All |
| **patients (Demographics)** | Read / Write | Read All | Read / Create | Read (Self Only) |
| **appointments** | Read / Write | Read / Write (Own) | Read / Write All | Read / Request (Self) |
| **medical_records (Clinical)**| Read / Audit | Read / Write (Assigned)| **NO ACCESS** | Read (Self Only) |

### Key Access Rules Enforced by RBAC Engine:
1. **Doctors** can view and add clinical diagnoses/prescriptions (medical_records) for patients assigned to them, but cannot delete audit histories or manage system users.
2. **Receptionists** manage patient scheduling and demographic registrations (appointments, patients), but are strictly prevented from viewing sensitive clinical narratives (medical_records).
3. **Patients** can only access their own appointments and medical summary records.
4. **Admins** oversee system integrity, user account roles, and security audit logs.

---

## 3. Repository Directory Structure

```text
hospital_rbac_project/
│
├── README.md                    # Project documentation and execution instructions
├── setup_hospital_db.py         # Schema initialization (DDL: Tables, Keys, Indexes)
├── insert_mock_data.py          # Seeding script (50+ realistic patients, staff, records)
├── rbac_security.py             # Security engine enforcing access permissions & sessions
├── app_demo.py                  # End-to-end demonstration script simulating role logins
├── security_audit_queries.sql   # SQL audit queries for hospital administrators
└── hospital_secure.db           # Generated SQLite database file (created by setup)
```

---

## 4. Setup and Execution Guide

### Prerequisites
- Python 3.8 or higher installed on your system.
- No external Python pip dependencies required (uses built-in sqlite3 and hashlib).

### Step 1: Initialize the Database Schema
Open your terminal in the project directory and run:
```bash
python3 setup_hospital_db.py
```
*Expected Output:* Confirms successful creation of hospital_secure.db along with 7 normalized relational tables and performance indexes.

### Step 2: Populate Mock Healthcare Data
Run the seeding script to insert doctors, receptionists, 50+ patients, appointments, and clinical records:
```bash
python3 insert_mock_data.py
```
*Expected Output:* Prints a summary of seeded user accounts, default passwords, and total records generated across all departments.

### Step 3: Run the RBAC Live Demonstration
Execute the verification script to observe simulated logins and access checks:
```bash
python3 app_demo.py
```
*Expected Output:* Demonstrates successful medical record retrieval by a **Doctor**, followed by a receptionist attempt to view medical records that is properly intercepted and denied by the RBAC engine (Access Denied).

### Step 4: Execute Administrative Security Audits
You can run the audit queries using the SQLite command-line interface or any database GUI:
```bash
sqlite3 hospital_secure.db < security_audit_queries.sql
```
