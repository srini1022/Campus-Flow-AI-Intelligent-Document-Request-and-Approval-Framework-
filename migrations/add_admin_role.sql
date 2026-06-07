-- Add admin role to users table
ALTER TABLE users MODIFY COLUMN role ENUM('student', 'manager', 'hod', 'admin') NOT NULL;

-- Create default admin account (password: admin123)
-- Password hash for 'admin123' using bcrypt
INSERT INTO users (username, email, password, role) 
VALUES ('admin', 'admin@college.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfR3q3jW3u', 'admin')
ON DUPLICATE KEY UPDATE role='admin';
