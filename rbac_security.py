#!/usr/bin/env python3
"""
rbac_security.py
Implements Role-Based Access Control (RBAC) verification logic for hospital tables.
Enforces separation of duties between Admins, Doctors, Receptionists, and Patients.
"""

import sqlite3
import hashlib

PERMISSION_MATRIX = {
    "Admin": {
        "users": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "roles": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "user_roles": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "doctors": ["SELECT", "INSERT", "UPDATE"],
        "patients": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "appointments": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "medical_records": ["SELECT"]
    },
    "Doctor": {
        "users": ["SELECT"],
        "doctors": ["SELECT", "UPDATE"],
        "patients": ["SELECT"],
        "appointments": ["SELECT", "UPDATE"],
        "medical_records": ["SELECT", "INSERT", "UPDATE"]
    },
    "Receptionist": {
        "users": ["SELECT"],
        "doctors": ["SELECT"],
        "patients": ["SELECT", "INSERT", "UPDATE"],
        "appointments": ["SELECT", "INSERT", "UPDATE", "DELETE"],
        "medical_records": []
    },
    "Patient": {
        "doctors": ["SELECT"],
        "patients": ["SELECT"],
        "appointments": ["SELECT"],
        "medical_records": ["SELECT"]
    }
}


class SecurityContext:
    def __init__(self, user_id, username, full_name, roles):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.roles = set(roles)

    def has_role(self, role_name):
        return role_name in self.roles


class RBACManager:
    def __init__(self, db_conn):
        self.db = db_conn

    def authenticate(self, username, password):
        cursor = self.db.cursor()
        pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()

        cursor.execute("""
            SELECT user_id, username, full_name, is_active
            FROM users
            WHERE username = ? AND password_hash = ?;
        """, (username, pw_hash))
        user_row = cursor.fetchone()

        if not user_row:
            raise PermissionError("Authentication Failed: Invalid username or password.")
        
        user_id, uname, fname, is_active = user_row
        if not is_active:
            raise PermissionError(f"Authentication Failed: Account '{uname}' is suspended.")

        cursor.execute("""
            SELECT r.role_name
            FROM roles r
            JOIN user_roles ur ON r.role_id = ur.role_id
            WHERE ur.user_id = ?;
        """, (user_id,))
        role_rows = cursor.fetchall()
        roles = [r[0] for r in role_rows]

        return SecurityContext(user_id, uname, fname, roles)

    def check_permission(self, context, table_name, operation):
        operation = operation.upper()
        if not context.roles:
            raise PermissionError(f"Access Denied: User '{context.username}' has no assigned roles.")

        for role in context.roles:
            allowed_ops = PERMISSION_MATRIX.get(role, {}).get(table_name, [])
            if operation in allowed_ops:
                return True

        roles_str = ", ".join(context.roles)
        raise PermissionError(
            f"Access Denied [RBAC Enforcement]: Role(s) '{roles_str}' do not have '{operation}' permission on table '{table_name}'."
        )

    def execute_secure_query(self, context, table_name, operation, query, params=()):
        self.check_permission(context, table_name, operation)

        cursor = self.db.cursor()
        cursor.execute(query, params)
        if operation == "SELECT":
            return cursor.fetchall(), cursor.description
        else:
            self.db.commit()
            return cursor.rowcount, None
