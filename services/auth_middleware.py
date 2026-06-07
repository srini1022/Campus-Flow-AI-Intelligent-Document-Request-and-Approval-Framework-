"""
AuthMiddleware - First Login Flow Management
Enforces password reset and profile completion on first login
"""

from database import query_db
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()


class AuthMiddleware:
    """Middleware for enforcing first login requirements"""
    
    @staticmethod
    def check_first_login_requirements(user_id):
        """
        Check if user needs password reset or profile completion
        
        Args:
            user_id (int): User ID to check
            
        Returns:
            dict: {
                'must_reset_password': bool,
                'profile_complete': bool
            }
        """
        user = query_db(
            "SELECT must_reset_password, profile_complete FROM users WHERE user_id=%s",
            (user_id,),
            fetchone=True
        )
        
        if not user:
            return {'must_reset_password': False, 'profile_complete': True}
        
        return {
            'must_reset_password': bool(user.get('must_reset_password', 0)),
            'profile_complete': bool(user.get('profile_complete', 1))
        }
    
    @staticmethod
    def force_password_reset(user_id, new_password):
        """
        Update password and clear must_reset_password flag
        
        Args:
            user_id (int): User ID
            new_password (str): New password (plaintext)
            
        Returns:
            bool: Success status
        """
        # Validate password
        if not new_password or len(new_password) < 8:
            return False
        
        # Hash password
        hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        
        # Update password and clear flag
        try:
            query_db(
                """UPDATE users 
                   SET password=%s, must_reset_password=0 
                   WHERE user_id=%s""",
                (hashed_password, user_id),
                commit=True
            )
            return True
        except Exception as e:
            print(f"Error resetting password: {str(e)}")
            return False
    
    @staticmethod
    def force_profile_completion(user_id, profile_data):
        """
        Update student profile and set profile_complete=1
        
        Args:
            user_id (int): User ID
            profile_data (dict): Profile data with keys:
                - name: Student name
                - department: Department
                - semester: Semester (int)
                - email: Email address
                
        Returns:
            bool: Success status
        """
        # Validate required fields
        required_fields = ['name', 'department', 'semester', 'email']
        for field in required_fields:
            if not profile_data.get(field):
                return False
        
        try:
            # Get student_id from user_id
            student = query_db(
                "SELECT student_id FROM students WHERE user_id=%s",
                (user_id,),
                fetchone=True
            )
            
            if not student:
                return False
            
            student_id = student['student_id']
            
            # Update student profile
            query_db(
                """UPDATE students 
                   SET name=%s, department=%s, semester=%s, email=%s, profile_complete=1 
                   WHERE student_id=%s""",
                (
                    profile_data['name'],
                    profile_data['department'],
                    int(profile_data['semester']),
                    profile_data['email'],
                    student_id
                ),
                commit=True
            )
            
            # Update users table profile_complete flag
            query_db(
                "UPDATE users SET profile_complete=1 WHERE user_id=%s",
                (user_id,),
                commit=True
            )
            
            return True
        except Exception as e:
            print(f"Error completing profile: {str(e)}")
            return False
    
    @staticmethod
    def get_first_login_redirect(user_id):
        """
        Determine where to redirect user based on first login requirements
        
        Args:
            user_id (int): User ID
            
        Returns:
            str: Redirect URL or None if no redirect needed
        """
        requirements = AuthMiddleware.check_first_login_requirements(user_id)
        
        if requirements['must_reset_password']:
            return '/reset_password'
        
        if not requirements['profile_complete']:
            return '/complete_profile'
        
        return None
