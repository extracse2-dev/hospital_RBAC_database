-- ==============================================================================
-- security_audit_queries.sql
-- 5 Practical SQL queries used by Hospital IT Administrators for auditing
-- access roles, clinical activity, and departmental patient statistics.
-- ==============================================================================

-- QUERY 1: List all system users and their associated active roles.
-- Used during compliance reviews to ensure no unauthorized administrative accounts exist.
SELECT 
    u.user_id,
    u.username,
    u.full_name,
    u.email,
    r.role_name,
    CASE WHEN u.is_active = 1 THEN 'Active' ELSE 'Suspended' END AS account_status
FROM users u
JOIN user_roles ur ON u.user_id = ur.user_id
JOIN roles r ON ur.role_id = r.role_id
ORDER BY r.role_name, u.username;


-- QUERY 2: Find all appointments for a specific doctor (e.g., Dr. Elena Vance).
-- Enables clinical supervisors to audit daily workload and schedule compliance.
SELECT 
    a.appointment_id,
    a.appointment_date,
    p.first_name || ' ' || p.last_name AS patient_name,
    p.phone AS patient_contact,
    a.status,
    a.reason_for_visit
FROM appointments a
JOIN doctors d ON a.doctor_id = d.doctor_id
JOIN users doc_u ON d.user_id = doc_u.user_id
JOIN patients p ON a.patient_id = p.patient_id
WHERE doc_u.username = 'dr_vance'
ORDER BY a.appointment_date DESC;


-- QUERY 3: View comprehensive patient medical history ordered by visit date.
-- Provides attending physicians with chronologically ordered clinical narratives.
SELECT 
    p.first_name || ' ' || p.last_name AS patient_name,
    m.visit_date,
    doc_u.full_name AS attending_physician,
    d.specialty,
    m.symptoms,
    m.diagnosis,
    m.prescribed_medications
FROM medical_records m
JOIN patients p ON m.patient_id = p.patient_id
JOIN doctors d ON m.doctor_id = d.doctor_id
JOIN users doc_u ON d.user_id = doc_u.user_id
ORDER BY m.visit_date DESC
LIMIT 15;


-- QUERY 4: Count total appointments processed per receptionist.
-- Monitors administrative productivity and front-desk booking volume.
SELECT 
    rec_u.full_name AS receptionist_name,
    rec_u.email,
    COUNT(a.appointment_id) AS total_appointments_booked,
    SUM(CASE WHEN a.status = 'Completed' THEN 1 ELSE 0 END) AS completed_visits,
    SUM(CASE WHEN a.status = 'Scheduled' THEN 1 ELSE 0 END) AS upcoming_visits
FROM users rec_u
JOIN user_roles ur ON rec_u.user_id = ur.user_id
JOIN roles r ON ur.role_id = r.role_id
LEFT JOIN appointments a ON rec_u.user_id = a.created_by_user_id
WHERE r.role_name = 'Receptionist'
GROUP BY rec_u.user_id, rec_u.full_name
ORDER BY total_appointments_booked DESC;


-- QUERY 5: Show summary of patients treated and appointments per medical department.
-- Assists hospital leadership in resource allocation and department staffing.
SELECT 
    d.department,
    d.specialty,
    COUNT(DISTINCT a.patient_id) AS unique_patients_seen,
    COUNT(a.appointment_id) AS total_appointments,
    COUNT(m.record_id) AS clinical_records_logged
FROM doctors d
LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
LEFT JOIN medical_records m ON d.doctor_id = m.doctor_id
GROUP BY d.department, d.specialty
ORDER BY total_appointments DESC;
