-- Create CollegeSchema database
CREATE DATABASE IF NOT EXISTS CollegeSchema;
USE CollegeSchema;

-- Create college_students table
CREATE TABLE IF NOT EXISTS college_students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    usn VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(10) NOT NULL,
    department VARCHAR(50) NOT NULL,
    semester INT NOT NULL,
    enrollment_status VARCHAR(20) DEFAULT 'active',
    fee_status VARCHAR(20) DEFAULT 'paid',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert dummy data
INSERT INTO college_students (name, usn, email, phone, department, semester, enrollment_status, fee_status) VALUES
('John Doe', 'CS22CS001', 'john.doe@college.edu', '9876543210', 'CSE', 4, 'active', 'paid'),
('Jane Smith', 'CS22CS002', 'jane.smith@college.edu', '9876543211', 'CSE', 4, 'active', 'paid'),
('Bob Johnson', 'CS22CS003', 'bob.johnson@college.edu', '9876543212', 'CSE', 3, 'active', 'pending'),
('Alice Williams', 'EC22EC001', 'alice.williams@college.edu', '9876543213', 'ECE', 4, 'active', 'paid'),
('Charlie Brown', 'ME22ME001', 'charlie.brown@college.edu', '9876543214', 'ME', 2, 'active', 'paid'),
('Diana Prince', 'CS22CS004', 'diana.prince@college.edu', '9876543215', 'CSE', 4, 'inactive', 'pending'),
('Eve Davis', 'CS22CS005', 'eve.davis@college.edu', '9876543216', 'CSE', 4, 'active', 'paid'),
('Frank Miller', 'EC22EC002', 'frank.miller@college.edu', '9876543217', 'ECE', 3, 'active', 'paid');
