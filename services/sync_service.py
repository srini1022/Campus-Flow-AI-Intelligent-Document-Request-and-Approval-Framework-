"""
SyncService - Pre-Registration System
Automatically creates user accounts when students are added to CollegeSchema
"""

import random
import time
import json
from database import query_db
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()


class SyncService:
    """Service for syncing students from CollegeSchema to aifinal"""
    
    def __init__(self):
        """Initialize SyncService"""
        self.synced_count = 0
        self.skipped_count = 0
        self.errors = []
        self.credentials = []
    
    def sync_new_students(self):
        """
        Poll CollegeSchema for new students and auto-create accounts
        
        Returns:
            dict: {
                'synced': int,
                'skipped': int,
                'errors': list,
                'credentials': list
            }
        """
        # Reset counters
        self.synced_count = 0
        self.skipped_count = 0
        self.errors = []
        self.credentials = []
        
        try:
            # Step 1: Fetch all active students from CollegeSchema
            college_students = query_db(
                "SELECT * FROM CollegeSchema.college_students WHERE enrollment_status='active'"
            )
            
            if not college_students:
                self.errors.append("No active students found in CollegeSchema")
                return self._build_result()
            
            # Step 2: Process each student
            for student in college_students:
                try:
                    self._process_student(student)
                except Exception as e:
                    self.errors.append(f"Failed to sync {student.get('usn', 'UNKNOWN')}: {str(e)}")
                    continue
            
            # Step 3: Log sync results
            self._log_sync_results()
            
        except Exception as e:
            self.errors.append(f"Database connection error: {str(e)}")
        
        return self._build_result()
    
    def _process_student(self, student):
        """
        Process a single student record
        
        Args:
            student (dict): Student record from CollegeSchema
        """
        # Check if user already exists
        existing_user = query_db(
            "SELECT * FROM users WHERE username=%s",
            (student['usn'],),
            fetchone=True
        )
        
        if existing_user:
            self.skipped_count += 1
            return
        
        # Generate password
        password = self.generate_password()
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create user account
        user_id = self.create_user_account(student, hashed_password)
        
        # Track credentials for admin distribution
        self.credentials.append({
            'usn': student['usn'],
            'password': password,
            'email': student['email'],
            'name': student['name']
        })
        
        self.synced_count += 1
    
    def generate_password(self):
        """
        Generate 8-digit unique password
        
        Returns:
            str: 8-digit password
        """
        max_attempts = 100
        attempts = 0
        
        while attempts < max_attempts:
            # Generate 8-digit password
            password = ''.join([str(random.randint(0, 9)) for _ in range(8)])
            
            # Check uniqueness (this is a simplified check)
            # In production, you'd want to check against hashed passwords
            existing = query_db(
                "SELECT user_id FROM users WHERE username=%s",
                (password,),
                fetchone=True
            )
            
            if not existing:
                return password
            
            attempts += 1
        
        # Fallback: use timestamp-based password
        return str(int(time.time()))[-8:]
    
    def create_user_account(self, student, hashed_password):
        """
        Create user account in aifinal database
        
        Args:
            student (dict): Student record from CollegeSchema
            hashed_password (str): Bcrypt hashed password
            
        Returns:
            int: user_id of created account
        """
        # Create user account
        user_id = query_db(
            """INSERT INTO users 
               (username, email, password, role, must_reset_password, profile_complete) 
               VALUES (%s, %s, %s, 'student', 1, 0)""",
            (student['usn'], student['email'], hashed_password),
            commit=True
        )
        
        # Create student record (minimal, profile_complete=0)
        query_db(
            """INSERT INTO students 
               (user_id, name, usn, email, profile_complete) 
               VALUES (%s, %s, %s, %s, 0)""",
            (user_id, student['name'], student['usn'], student['email']),
            commit=True
        )
        
        return user_id
    
    def _log_sync_results(self):
        """Log sync results to sync_log table"""
        try:
            query_db(
                """INSERT INTO sync_log 
                   (sync_timestamp, students_synced, students_skipped, errors, credentials_generated) 
                   VALUES (NOW(), %s, %s, %s, %s)""",
                (
                    self.synced_count,
                    self.skipped_count,
                    json.dumps(self.errors),
                    json.dumps(self.credentials)
                ),
                commit=True
            )
        except Exception as e:
            self.errors.append(f"Failed to log sync results: {str(e)}")
    
    def _build_result(self):
        """Build result dictionary"""
        return {
            'synced': self.synced_count,
            'skipped': self.skipped_count,
            'errors': self.errors,
            'credentials': self.credentials
        }
