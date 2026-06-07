-- ============================================================================
-- COMPLETE DATABASE SCHEMA FOR RBAC STUDENT DOCUMENT REQUEST SYSTEM
-- ============================================================================
-- This file contains the complete schema for all databases used in the system
-- Last Updated: 2026-04-22
-- ============================================================================

-- ============================================================================
-- DATABASE 1: aifinal (Main Application Database)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS aifinal;
USE aifinal;

-- ----------------------------------------------------------------------------
-- Table: users
-- Description: Stores all user accounts (students, managers, HOD, admin)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT 'Username (USN for students)',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT 'Email address',
    password VARCHAR(255) NOT NULL COMMENT 'Bcrypt hashed password',
    role ENUM('student', 'manager', 'hod', 'admin') NOT NULL COMMENT 'User role',
    must_reset_password BOOLEAN DEFAULT 0 COMMENT 'Flag for forcing password reset on first login',
    profile_complete BOOLEAN DEFAULT 1 COMMENT 'Flag for tracking profile completion (0 for auto-created accounts)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Account creation timestamp',
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='User accounts table';

-- ----------------------------------------------------------------------------
-- Table: students
-- Description: Stores student-specific information
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT 'Foreign key to users table',
    name VARCHAR(100) DEFAULT NULL COMMENT 'Student full name',
    usn VARCHAR(20) DEFAULT NULL COMMENT 'University Seat Number (Register Number)',
    department VARCHAR(50) DEFAULT NULL COMMENT 'Department (CSE, ECE, ME, etc.)',
    faculty VARCHAR(10) DEFAULT NULL COMMENT 'Faculty (FET, FAD, FNS)',
    semester INT DEFAULT NULL COMMENT 'Current semester',
    email VARCHAR(100) DEFAULT NULL COMMENT 'Student email',
    phone VARCHAR(15) DEFAULT NULL COMMENT 'Student phone number',
    fee_status VARCHAR(20) DEFAULT NULL COMMENT 'Fee payment status (Paid, Pending)',
    public_key TEXT DEFAULT NULL COMMENT 'RSA public key for digital signature verification',
    profile_complete BOOLEAN DEFAULT 1 COMMENT 'Flag for tracking if student has completed profile after first login',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_usn (usn)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Student information table';

-- ----------------------------------------------------------------------------
-- Table: requests
-- Description: Stores document requests submitted by students
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL COMMENT 'Foreign key to students table',
    request_type VARCHAR(50) DEFAULT NULL COMMENT 'Type of document requested (Study Certificate, Scholarship, etc.)',
    reason TEXT DEFAULT NULL COMMENT 'Reason for request',
    status VARCHAR(30) DEFAULT 'SUBMITTED' COMMENT 'Request status (SUBMITTED, PENDING_MANAGER, PENDING_HOD, APPROVED, REJECTED)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Request creation timestamp',
    
    -- Request form fields
    mobile_number VARCHAR(20) DEFAULT NULL COMMENT 'Student mobile number',
    pin_code VARCHAR(20) DEFAULT NULL COMMENT 'Student pin code',
    telephone VARCHAR(20) DEFAULT NULL COMMENT 'Student telephone',
    form_email VARCHAR(100) DEFAULT NULL COMMENT 'Email from request form',
    register_number VARCHAR(50) DEFAULT NULL COMMENT 'Register number from form',
    course VARCHAR(100) DEFAULT NULL COMMENT 'Course name',
    faculty VARCHAR(100) DEFAULT NULL COMMENT 'Faculty name',
    batch VARCHAR(50) DEFAULT NULL COMMENT 'Batch year',
    study_mode VARCHAR(20) DEFAULT NULL COMMENT 'Study mode (Full-time, Part-time)',
    
    -- Digital signature and cryptographic security
    digital_signature LONGTEXT DEFAULT NULL COMMENT 'Base64 encoded RSA-2048 digital signature',
    public_key TEXT DEFAULT NULL COMMENT 'RSA public key in PEM format for signature verification',
    request_hash VARCHAR(64) DEFAULT NULL COMMENT 'SHA-256 hash of request payload for integrity verification',
    
    -- Rejection reasons
    rejection_reason TEXT DEFAULT NULL COMMENT 'Reason for rejection by Manager or HOD',
    hod_rejection_reason TEXT DEFAULT NULL COMMENT 'Reason provided by HOD when returning request to Manager',
    
    -- Agent routing information
    agent_score INT DEFAULT NULL COMMENT 'AI agent validation score (0-100)',
    routed_by VARCHAR(50) DEFAULT NULL COMMENT 'Who routed the request (AGENT, MANAGER)',
    routed_at TIMESTAMP DEFAULT NULL COMMENT 'When request was routed',
    
    -- Certificate information
    certificate_id VARCHAR(50) DEFAULT NULL COMMENT 'Certificate ID if approved',
    
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_student_id (student_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Document requests table';

-- ----------------------------------------------------------------------------
-- Table: validation_results
-- Description: Stores AI agent validation results
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS validation_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL COMMENT 'Foreign key to requests table',
    validation_score INT DEFAULT NULL COMMENT 'Validation score (0-100)',
    validation_status ENUM('auto_approved', 'transferred') DEFAULT NULL COMMENT 'Validation status',
    agent_reasoning TEXT DEFAULT NULL COMMENT 'Agent reasoning for decision',
    validation_details JSON DEFAULT NULL COMMENT 'Detailed validation breakdown (JSON)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Validation timestamp',
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    INDEX idx_request_id (request_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='AI agent validation results';

-- ----------------------------------------------------------------------------
-- Table: agent_decisions
-- Description: Stores AI agent routing decisions with detailed reasoning
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS agent_decisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL COMMENT 'Foreign key to requests table',
    decision_type ENUM('send_to_hod', 'send_to_manager') DEFAULT NULL COMMENT 'Routing decision',
    decision_reason TEXT DEFAULT NULL COMMENT 'Brief reason for decision',
    detailed_reason TEXT DEFAULT NULL COMMENT 'Human-readable detailed explanation of agent routing decision',
    score INT DEFAULT NULL COMMENT 'Validation score (0-100)',
    issues_found JSON DEFAULT NULL COMMENT 'Issues found during validation (JSON)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Decision timestamp',
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    INDEX idx_request_id (request_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='AI agent routing decisions';

-- ----------------------------------------------------------------------------
-- Table: certificates
-- Description: Stores generated certificates with QR codes
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS certificates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    certificate_id VARCHAR(50) NOT NULL UNIQUE COMMENT 'Unique certificate identifier',
    request_id INT NOT NULL COMMENT 'Foreign key to requests table',
    student_id INT NOT NULL COMMENT 'Foreign key to students table',
    student_name VARCHAR(100) DEFAULT NULL COMMENT 'Student name',
    department VARCHAR(50) DEFAULT NULL COMMENT 'Department',
    request_type VARCHAR(50) DEFAULT NULL COMMENT 'Type of certificate',
    signature_path TEXT DEFAULT NULL COMMENT 'Path to HOD signature image',
    pdf_path TEXT DEFAULT NULL COMMENT 'Path to generated PDF certificate',
    qr_path TEXT DEFAULT NULL COMMENT 'Path to QR code image',
    document_hash TEXT DEFAULT NULL COMMENT 'SHA256 hash of PDF for verification',
    verification_url TEXT DEFAULT NULL COMMENT 'Public verification URL',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Certificate generation timestamp',
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    INDEX idx_certificate_id (certificate_id),
    INDEX idx_request_id (request_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Generated certificates table';

-- ----------------------------------------------------------------------------
-- Table: sync_log
-- Description: Logs pre-registration sync operations from CollegeSchema
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sync_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    sync_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'When the sync operation ran',
    students_synced INT DEFAULT 0 COMMENT 'Number of new students synced',
    students_skipped INT DEFAULT 0 COMMENT 'Number of students skipped (already exist)',
    errors TEXT DEFAULT NULL COMMENT 'JSON array of errors encountered during sync',
    credentials_generated TEXT DEFAULT NULL COMMENT 'JSON array of generated credentials for admin distribution',
    INDEX idx_sync_timestamp (sync_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Log of sync operations from CollegeSchema to aifinal';


-- ============================================================================
-- DATABASE 2: CollegeSchema (Authoritative Student Records)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS CollegeSchema;
USE CollegeSchema;

-- ----------------------------------------------------------------------------
-- Table: college_students
-- Description: Authoritative source of truth for student records
-- Managed by college administration (outside this system)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS college_students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT 'Student full name',
    usn VARCHAR(20) NOT NULL UNIQUE COMMENT 'University Seat Number (Register Number)',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT 'Student email',
    phone VARCHAR(10) NOT NULL COMMENT 'Student phone number',
    department VARCHAR(50) NOT NULL COMMENT 'Department (CSE, ECE, ME, etc.)',
    semester INT NOT NULL COMMENT 'Current semester',
    enrollment_status VARCHAR(20) DEFAULT 'active' COMMENT 'Enrollment status (active, inactive, graduated)',
    fee_status VARCHAR(20) DEFAULT 'paid' COMMENT 'Fee payment status (paid, pending)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Record creation timestamp',
    INDEX idx_usn (usn),
    INDEX idx_enrollment_status (enrollment_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Authoritative student records (managed by college admin)';

-- Insert sample data for testing
INSERT INTO college_students (name, usn, email, phone, department, semester, enrollment_status, fee_status) VALUES
('Aarav Sharma', 'CS22CS001', 'aarav.sharma@college.edu', '9876543210', 'CSE', 4, 'active', 'paid'),
('Diya Patel', 'CS22CS002', 'diya.patel@college.edu', '9876543211', 'CSE', 4, 'active', 'paid'),
('Arjun Kumar', 'CS22CS003', 'arjun.kumar@college.edu', '9876543212', 'CSE', 3, 'active', 'pending'),
('Ananya Reddy', 'EC22EC001', 'ananya.reddy@college.edu', '9876543213', 'ECE', 4, 'active', 'paid'),
('Rohan Gupta', 'ME22ME001', 'rohan.gupta@college.edu', '9876543214', 'ME', 2, 'active', 'paid'),
('Priya Singh', 'CS22CS004', 'priya.singh@college.edu', '9876543215', 'CSE', 4, 'inactive', 'pending'),
('Ishaan Verma', 'CS22CS005', 'ishaan.verma@college.edu', '9876543216', 'CSE', 4, 'active', 'paid'),
('Kavya Nair', 'EC22EC002', 'kavya.nair@college.edu', '9876543217', 'ECE', 3, 'active', 'paid')
ON DUPLICATE KEY UPDATE name=name;


-- ============================================================================
-- FIXED ADMIN ACCOUNT (PERMANENT - CANNOT BE DELETED)
-- ============================================================================

USE aifinal;

-- Create fixed admin account
-- Password: Admin@123 (bcrypt hash)
INSERT INTO users (user_id, username, email, password, role, must_reset_password, profile_complete, created_at) 
VALUES (1, 'admin', 'admin@college.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfR3q3jW3u', 'admin', 0, 1, NOW())
ON DUPLICATE KEY UPDATE 
    username='admin', 
    email='admin@college.edu', 
    password='$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfR3q3jW3u',
    role='admin';

-- Prevent deletion of admin account with trigger
DELIMITER $$

DROP TRIGGER IF EXISTS prevent_admin_deletion$$
CREATE TRIGGER prevent_admin_deletion
BEFORE DELETE ON users
FOR EACH ROW
BEGIN
    IF OLD.user_id = 1 OR OLD.role = 'admin' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot delete admin account. Admin account is permanent.';
    END IF;
END$$

DROP TRIGGER IF EXISTS prevent_admin_role_change$$
CREATE TRIGGER prevent_admin_role_change
BEFORE UPDATE ON users
FOR EACH ROW
BEGIN
    IF OLD.user_id = 1 AND NEW.role != 'admin' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot change admin role. Admin account must remain admin.';
    END IF;
    IF OLD.user_id = 1 AND NEW.user_id != 1 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot change admin user_id. Admin account is permanent.';
    END IF;
END$$

DELIMITER ;

-- Display admin credentials
SELECT '============================================' AS '';
SELECT 'FIXED ADMIN ACCOUNT CREATED' AS '';
SELECT '============================================' AS '';
SELECT 'Email: admin@college.edu' AS '';
SELECT 'Password: Admin@123' AS '';
SELECT 'This account CANNOT be deleted or modified' AS '';
SELECT '============================================' AS '';


-- ============================================================================
-- SUMMARY OF DATABASES AND TABLES
-- ============================================================================

/*
DATABASE: aifinal (Main Application)
  - users                 : User accounts (student, manager, hod, admin)
  - students              : Student-specific information
  - requests              : Document requests with digital signatures
  - validation_results    : AI agent validation results
  - agent_decisions       : AI agent routing decisions
  - certificates          : Generated certificates with QR codes
  - sync_log              : Pre-registration sync operation logs

DATABASE: CollegeSchema (Authoritative Records)
  - college_students      : Source of truth for student records (managed by college admin)

RELATIONSHIPS:
  - users.user_id → students.user_id (1:1)
  - students.student_id → requests.student_id (1:N)
  - requests.request_id → validation_results.request_id (1:1)
  - requests.request_id → agent_decisions.request_id (1:1)
  - requests.request_id → certificates.request_id (1:1)
  - CollegeSchema.college_students → aifinal.users (via sync_service)

ROLES:
  - student  : Submit requests, view status, download certificates
  - manager  : Review requests with score < 90, forward to HOD or reject
  - hod      : Approve/reject requests, generate certificates, return to manager
  - admin    : Sync students from CollegeSchema, manage pre-registration

WORKFLOW:
  1. Admin syncs students from CollegeSchema → Creates accounts in aifinal
  2. Student logs in (first time: reset password + complete profile)
  3. Student submits request with digital signature
  4. AI agent validates request (score 0-100)
     - Score ≥ 90: Auto-route to HOD
     - Score < 90: Route to Manager for review
  5. Manager reviews and forwards to HOD or rejects
  6. HOD approves (generates certificate) or rejects or returns to Manager
  7. Student downloads certificate with QR code
  8. Public can verify certificate via QR code
*/

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
