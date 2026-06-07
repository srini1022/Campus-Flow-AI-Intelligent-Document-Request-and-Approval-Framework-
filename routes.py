from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file
import io
import base64
import hashlib
import json
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.exceptions import InvalidSignature
from flask_bcrypt import Bcrypt
from database import query_db
from functools import wraps
from agents.validation_agent import ValidationAgent

main_blueprint = Blueprint('main', __name__)
bcrypt = Bcrypt()

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session or session.get('role') != role:
                flash("Unauthorized access. Please log in with the appropriate role.", "danger")
                return redirect(url_for('main.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@main_blueprint.route('/')
def index():
    return render_template('index.html')

@main_blueprint.route('/register', methods=['GET', 'POST'])
def register():
    """
    DISABLED: Student self-registration is not allowed.
    Students are created by admin via sync from CollegeSchema.
    Only Manager and HOD can register manually.
    """
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        # SECURITY: Prevent student self-registration
        if role == 'student':
            flash("Student registration is disabled. Students are registered by admin only.", "danger")
            return redirect(url_for('main.login'))
        
        # Only allow Manager and HOD registration
        if role not in ['manager', 'hod']:
            flash("Invalid role. Only Manager and HOD can register.", "danger")
            return redirect(url_for('main.register'))
        
        existing_user = query_db("SELECT * FROM users WHERE username=%s OR email=%s", (username, email), fetchone=True)
        if existing_user:
            flash("Username or Email already exists.", "danger")
            return redirect(url_for('main.register'))
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            user_id = query_db("INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)",
                               (username, email, hashed_password, role), commit=True)
                
            flash("Registration successful. Please login.", "success")
            return redirect(url_for('main.login'))
        except Exception as e:
            flash(f"Error during registration: {str(e)}", "danger")
            return redirect(url_for('main.register'))

    return render_template('register.html')

@main_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = query_db("SELECT * FROM users WHERE email=%s", (email,), fetchone=True)
        
        if user and bcrypt.check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            # Check first login requirements for students
            if user['role'] == 'student':
                from services.auth_middleware import AuthMiddleware
                redirect_url = AuthMiddleware.get_first_login_redirect(user['user_id'])
                if redirect_url:
                    return redirect(redirect_url)
                return redirect(url_for('main.student_dashboard'))
            elif user['role'] == 'manager':
                return redirect(url_for('main.manager_dashboard'))
            elif user['role'] == 'hod':
                return redirect(url_for('main.hod_dashboard'))
            elif user['role'] == 'admin':
                return redirect(url_for('main.admin_dashboard'))
        else:
            flash("Invalid email or password.", "danger")
            
    return render_template('login.html')

@main_blueprint.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    """Force password reset on first login"""
    if 'user_id' not in session:
        return redirect(url_for('main.login'))
    
    if request.method == 'POST':
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        if not new_password or len(new_password) < 8:
            flash("Password must be at least 8 characters long.", "danger")
            return render_template('reset_password.html')
        
        if new_password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('reset_password.html')
        
        from services.auth_middleware import AuthMiddleware
        if AuthMiddleware.force_password_reset(session['user_id'], new_password):
            flash("Password reset successfully. Please complete your profile.", "success")
            return redirect(url_for('main.complete_profile'))
        else:
            flash("Error resetting password. Please try again.", "danger")
    
    return render_template('reset_password.html')

@main_blueprint.route('/complete_profile', methods=['GET', 'POST'])
def complete_profile():
    """Force profile completion on first login"""
    if 'user_id' not in session:
        return redirect(url_for('main.login'))
    
    if request.method == 'POST':
        profile_data = {
            'name': request.form.get('name', '').strip(),
            'department': request.form.get('department', '').strip(),
            'semester': request.form.get('semester', '').strip(),
            'email': request.form.get('email', '').strip()
        }
        
        # Validate required fields
        if not all(profile_data.values()):
            flash("All fields are required.", "danger")
            return render_template('complete_profile.html')
        
        from services.auth_middleware import AuthMiddleware
        if AuthMiddleware.force_profile_completion(session['user_id'], profile_data):
            flash("Profile completed successfully. Welcome!", "success")
            return redirect(url_for('main.student_dashboard'))
        else:
            flash("Error completing profile. Please try again.", "danger")
    
    return render_template('complete_profile.html')

@main_blueprint.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('main.login'))

@main_blueprint.route('/student_dashboard')
@role_required('student')
def student_dashboard():
    student_details = query_db("SELECT * FROM students WHERE user_id=%s", (session['user_id'],), fetchone=True)
    requests = []
    if student_details:
        requests = query_db("""
            SELECT r.*, ad.score, ad.routing_explanation, ad.detailed_reason
            FROM requests r
            LEFT JOIN agent_decisions ad ON r.request_id = ad.request_id
            WHERE r.student_id=%s 
            ORDER BY r.created_at DESC
        """, (student_details['student_id'],))
        
        # Parse agent_routing_explanation from JSON for each request
        for req in (requests or []):
            if req.get('agent_routing_explanation'):
                try:
                    req['agent_routing_explanation'] = json.loads(req['agent_routing_explanation'])
                except (json.JSONDecodeError, TypeError):
                    req['agent_routing_explanation'] = None
            if req.get('routing_explanation'):
                try:
                    req['routing_explanation'] = json.loads(req['routing_explanation'])
                except (json.JSONDecodeError, TypeError):
                    req['routing_explanation'] = None
    
    return render_template('student_dashboard.html', student=student_details, requests=requests)

def verify_signature(public_pem, signature_b64, payload_string):
    if not public_pem or not signature_b64:
        return False
    try:
        public_key = serialization.load_pem_public_key(public_pem.encode('utf-8'))
        signature = base64.b64decode(signature_b64)
        public_key.verify(
            signature,
            payload_string.encode('utf-8'),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False

@main_blueprint.route('/generate_keys', methods=['POST'])
@role_required('student')
def generate_keys():
    # 1. Generate RSA Key Pair
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()

    # 2. Serialize strings
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    )

    # 3. Save public key
    try:
        query_db("UPDATE students SET public_key = %s WHERE user_id = %s", (public_pem, session['user_id']), commit=True)
        flash("Your new Digital Identity has been generated.", "success")
    except Exception as e:
        flash("Error saving public key.", "danger")
        return redirect(url_for('main.student_dashboard'))

    return send_file(
        io.BytesIO(private_pem),
        as_attachment=True,
        download_name='private_key.pem',
        mimetype='application/x-pem-file'
    )

@main_blueprint.route('/submit_request', methods=['POST'])
@role_required('student')
def submit_request():
    student = query_db("SELECT * FROM students WHERE user_id=%s", (session['user_id'],), fetchone=True)
    if not student:
        flash("Student profile not found. Cannot submit request.", "danger")
        return redirect(url_for('main.student_dashboard'))

    request_type = request.form.get('request_type')
    reason = request.form.get('reason', '').strip()
    
    # Form Fields
    mobile_number = request.form.get('mobile_number')
    pin_code = request.form.get('pin_code')
    telephone = request.form.get('telephone')
    form_email = request.form.get('form_email')
    register_number = request.form.get('register_number')
    course = request.form.get('course')
    faculty = request.form.get('faculty')
    batch = request.form.get('batch')
    study_mode = request.form.get('study_mode')

    if not request_type or not reason:
        flash("Please provide all required fields.", "danger")
        return redirect(url_for('main.student_dashboard'))

    try:
        # ========== AUTOMATIC RSA DIGITAL SIGNATURE (BACKEND) ==========
        # Generate unique RSA key pair for this request (invisible to student)
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        public_key = private_key.public_key()
        
        # Serialize public key to PEM format
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        # Create request payload for signing
        request_payload = {
            'student_id': student['student_id'],
            'name': student.get('name'),
            'usn': student.get('usn'),
            'email': form_email,
            'mobile': mobile_number,
            'request_type': request_type,
            'reason': reason,
            'course': course,
            'faculty': faculty,
            'batch': batch
        }
        
        # Convert to JSON string (sorted keys for consistency)
        payload_string = json.dumps(request_payload, sort_keys=True)
        
        # Generate SHA-256 hash of the payload
        payload_hash = hashlib.sha256(payload_string.encode('utf-8')).hexdigest()
        
        # Sign the payload with private key
        signature = private_key.sign(
            payload_string.encode('utf-8'),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        
        # Encode signature as base64 for storage
        signature_b64 = base64.b64encode(signature).decode('utf-8')
        # ================================================================
        
        request_id = query_db(
            """INSERT INTO requests (
                student_id, request_type, reason, status, mobile_number, pin_code, telephone, 
                form_email, register_number, course, faculty, batch, study_mode,
                digital_signature, public_key, request_hash
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (student['student_id'], request_type, reason, 'SUBMITTED', 
             mobile_number, pin_code, telephone, form_email, register_number, 
             course, faculty, batch, study_mode,
             signature_b64, public_pem, payload_hash),
            commit=True
        )
        
        # Run enhanced validation agent with detailed reasoning
        from agents.enhanced_validation_agent import EnhancedValidationAgent
        agent = EnhancedValidationAgent()
        validation_data = {
            'name': student.get('name'),
            'usn': student.get('usn'),
            'email': student.get('email'),
            'phone': mobile_number,  # From form, not student profile
            'department': student.get('department'),
            # Additional form fields for validation
            'telephone': telephone,
            'pin_code': pin_code,
            'form_email': form_email,
            'register_number': register_number,
            'course': course,
            'faculty': faculty,
            'batch': batch,
            'study_mode': study_mode
        }
        
        validation_result = agent.validate_request(validation_data)
        agent.save_validation_result(request_id, validation_result)
        
        # Update request status based on validation result
        if validation_result['destination'] == 'HOD':
            query_db("UPDATE requests SET status='PENDING_HOD' WHERE request_id=%s", (request_id,), commit=True)
            flash(f"✅ Your request has been auto-approved by the agent (Score: {validation_result['score']}/100) and sent directly to HOD!", "success")
        elif validation_result['destination'] == 'MANAGER':
            query_db("UPDATE requests SET status='PENDING_MANAGER' WHERE request_id=%s", (request_id,), commit=True)
            flash(f"⚠️ Your request has been sent to Manager for review (Score: {validation_result['score']}/100).", "info")
        elif validation_result['destination'] == 'CANCELLED':
            query_db("UPDATE requests SET status='CANCELLED' WHERE request_id=%s", (request_id,), commit=True)
            flash(f"❌ Your request was cancelled by the validation agent (Score: {validation_result['score']}/100). Reason: {validation_result['reason']}", "danger")
        else:
            flash(f"⚠️ Your request has been submitted for review.", "info")
            
    except Exception as e:
        flash(f"Error submitting request: {str(e)}", "danger")

    return redirect(url_for('main.student_dashboard'))

@main_blueprint.route('/manager_dashboard')
@role_required('manager')
def manager_dashboard():
    # Pending requests for manager review
    pending_requests = query_db("""
        SELECT r.*, s.name, s.usn, s.department, 
               ad.detailed_reason, ad.score, ad.decision_reason, ad.routing_explanation
        FROM requests r 
        JOIN students s ON r.student_id = s.student_id 
        LEFT JOIN agent_decisions ad ON r.request_id = ad.request_id
        WHERE r.status = 'PENDING_MANAGER'
        ORDER BY r.created_at DESC
    """)
    for req in (pending_requests or []):
        # Parse agent_routing_explanation from JSON if it exists
        if req.get('agent_routing_explanation'):
            try:
                req['agent_routing_explanation'] = json.loads(req['agent_routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['agent_routing_explanation'] = None
        if req.get('routing_explanation'):
            try:
                req['routing_explanation'] = json.loads(req['routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['routing_explanation'] = None
        
        # ========== VERIFY DIGITAL SIGNATURE (AUTOMATIC) ==========
        if req.get('digital_signature') and req.get('public_key'):
            student_data = query_db("SELECT * FROM students WHERE student_id=%s", (req['student_id'],), fetchone=True)
            request_payload = {
                'student_id': req['student_id'],
                'name': student_data.get('name') if student_data else '',
                'usn': student_data.get('usn') if student_data else '',
                'email': req.get('form_email', ''),
                'mobile': req.get('mobile_number', ''),
                'request_type': req.get('request_type', ''),
                'reason': req.get('reason', ''),
                'course': req.get('course', ''),
                'faculty': req.get('faculty', ''),
                'batch': req.get('batch', '')
            }
            payload_string = json.dumps(request_payload, sort_keys=True)
            req['is_valid_signature'] = verify_signature(req['public_key'], req['digital_signature'], payload_string)
        else:
            req['is_valid_signature'] = None
        # ===========================================================
    
    # All requests (like HOD sees)
    all_requests = query_db("""
        SELECT r.*, s.name, s.usn, s.department,
               ad.detailed_reason, ad.score, ad.decision_reason, ad.routing_explanation
        FROM requests r 
        JOIN students s ON r.student_id = s.student_id 
        LEFT JOIN agent_decisions ad ON r.request_id = ad.request_id
        ORDER BY r.created_at DESC
    """)
    for req in (all_requests or []):
        # Parse agent_routing_explanation from JSON if it exists
        if req.get('agent_routing_explanation'):
            try:
                req['agent_routing_explanation'] = json.loads(req['agent_routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['agent_routing_explanation'] = None
        if req.get('routing_explanation'):
            try:
                req['routing_explanation'] = json.loads(req['routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['routing_explanation'] = None
        
        # ========== VERIFY DIGITAL SIGNATURE (AUTOMATIC) ==========
        if req.get('digital_signature') and req.get('public_key'):
            student_data = query_db("SELECT * FROM students WHERE student_id=%s", (req['student_id'],), fetchone=True)
            request_payload = {
                'student_id': req['student_id'],
                'name': student_data.get('name') if student_data else '',
                'usn': student_data.get('usn') if student_data else '',
                'email': req.get('form_email', ''),
                'mobile': req.get('mobile_number', ''),
                'request_type': req.get('request_type', ''),
                'reason': req.get('reason', ''),
                'course': req.get('course', ''),
                'faculty': req.get('faculty', ''),
                'batch': req.get('batch', '')
            }
            payload_string = json.dumps(request_payload, sort_keys=True)
            req['is_valid_signature'] = verify_signature(req['public_key'], req['digital_signature'], payload_string)
        else:
            req['is_valid_signature'] = None
        # ===========================================================
    
    all_students = query_db("SELECT * FROM students")
    return render_template('manager_dashboard.html', 
                          pending_requests=pending_requests, 
                          all_requests=all_requests,
                          students=all_students)

@main_blueprint.route('/manager/update_request/<int:request_id>', methods=['POST'])
@role_required('manager')
def manager_update_request(request_id):
    action = request.form.get('action')
    rejection_reason = request.form.get('rejection_reason', '').strip()
    
    if action == 'forward':
        new_status = 'PENDING_HOD'
    elif action == 'reject':
        if not rejection_reason:
            flash("You must provide a justification when rejecting a request.", "danger")
            return redirect(url_for('main.manager_dashboard'))
        new_status = 'REJECTED'
    else:
        flash("Invalid action.", "danger")
        return redirect(url_for('main.manager_dashboard'))

    try:
        if new_status == 'REJECTED':
            query_db("UPDATE requests SET status = %s, rejection_reason = %s WHERE request_id = %s AND status = 'PENDING_MANAGER'", (new_status, rejection_reason, request_id), commit=True)
        else:
            query_db("UPDATE requests SET status = %s WHERE request_id = %s AND status = 'PENDING_MANAGER'", (new_status, request_id), commit=True)
        action_text = "forwarded to HOD" if new_status == 'PENDING_HOD' else "rejected"
        flash(f"Request {request_id} has been {action_text}.", "success")
    except Exception as e:
        flash(f"Error updating request: {str(e)}", "danger")

    return redirect(url_for('main.manager_dashboard'))

@main_blueprint.route('/hod_dashboard')
@role_required('hod')
def hod_dashboard():
    pending_requests = query_db("""
        SELECT r.*, s.name, s.usn, s.department, ad.score, ad.routing_explanation, ad.detailed_reason
        FROM requests r 
        JOIN students s ON r.student_id = s.student_id 
        LEFT JOIN agent_decisions ad ON r.request_id = ad.request_id
        WHERE r.status = 'PENDING_HOD'
        ORDER BY r.created_at DESC
    """)
    for req in (pending_requests or []):
        # Parse agent_routing_explanation from JSON if it exists
        if req.get('agent_routing_explanation'):
            try:
                req['agent_routing_explanation'] = json.loads(req['agent_routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['agent_routing_explanation'] = None
        if req.get('routing_explanation'):
            try:
                req['routing_explanation'] = json.loads(req['routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['routing_explanation'] = None
        
        # ========== VERIFY DIGITAL SIGNATURE (AUTOMATIC) ==========
        if req.get('digital_signature') and req.get('public_key'):
            # Reconstruct the original payload
            student_data = query_db("SELECT * FROM students WHERE student_id=%s", (req['student_id'],), fetchone=True)
            request_payload = {
                'student_id': req['student_id'],
                'name': student_data.get('name') if student_data else '',
                'usn': student_data.get('usn') if student_data else '',
                'email': req.get('form_email', ''),
                'mobile': req.get('mobile_number', ''),
                'request_type': req.get('request_type', ''),
                'reason': req.get('reason', ''),
                'course': req.get('course', ''),
                'faculty': req.get('faculty', ''),
                'batch': req.get('batch', '')
            }
            payload_string = json.dumps(request_payload, sort_keys=True)
            req['is_valid_signature'] = verify_signature(req['public_key'], req['digital_signature'], payload_string)
        else:
            req['is_valid_signature'] = None
        # ===========================================================

    all_requests = query_db("""
        SELECT r.*, s.name, s.usn, s.department, ad.score, ad.routing_explanation, ad.detailed_reason
        FROM requests r 
        JOIN students s ON r.student_id = s.student_id 
        LEFT JOIN agent_decisions ad ON r.request_id = ad.request_id
        ORDER BY r.created_at DESC
    """)
    for req in (all_requests or []):
        # Parse agent_routing_explanation from JSON if it exists
        if req.get('agent_routing_explanation'):
            try:
                req['agent_routing_explanation'] = json.loads(req['agent_routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['agent_routing_explanation'] = None
        if req.get('routing_explanation'):
            try:
                req['routing_explanation'] = json.loads(req['routing_explanation'])
            except (json.JSONDecodeError, TypeError):
                req['routing_explanation'] = None
        
        # ========== VERIFY DIGITAL SIGNATURE (AUTOMATIC) ==========
        if req.get('digital_signature') and req.get('public_key'):
            student_data = query_db("SELECT * FROM students WHERE student_id=%s", (req['student_id'],), fetchone=True)
            request_payload = {
                'student_id': req['student_id'],
                'name': student_data.get('name') if student_data else '',
                'usn': student_data.get('usn') if student_data else '',
                'email': req.get('form_email', ''),
                'mobile': req.get('mobile_number', ''),
                'request_type': req.get('request_type', ''),
                'reason': req.get('reason', ''),
                'course': req.get('course', ''),
                'faculty': req.get('faculty', ''),
                'batch': req.get('batch', '')
            }
            payload_string = json.dumps(request_payload, sort_keys=True)
            req['is_valid_signature'] = verify_signature(req['public_key'], req['digital_signature'], payload_string)
        else:
            req['is_valid_signature'] = None
        # ===========================================================
    
    return render_template('hod_dashboard.html', pending_requests=pending_requests, all_requests=all_requests)

@main_blueprint.route('/hod/update_request/<int:request_id>', methods=['POST'])
@role_required('hod')
def hod_update_request(request_id):
    action = request.form.get('action')
    rejection_reason = request.form.get('rejection_reason', '').strip()
    hod_rejection_reason = request.form.get('hod_rejection_reason', '').strip()
    
    if action == 'approve':
        new_status = 'APPROVED'
    elif action == 'reject':
        if not rejection_reason:
            flash("You must provide a justification when rejecting a request.", "danger")
            return redirect(url_for('main.hod_dashboard'))
        new_status = 'REJECTED'
    elif action == 'return_to_manager':
        if not hod_rejection_reason:
            flash("You must provide a reason when returning request to Manager.", "danger")
            return redirect(url_for('main.hod_dashboard'))
        new_status = 'PENDING_MANAGER'
    else:
        flash("Invalid action.", "danger")
        return redirect(url_for('main.hod_dashboard'))

    try:
        if new_status == 'REJECTED':
            query_db("UPDATE requests SET status = %s, rejection_reason = %s WHERE request_id = %s AND status = 'PENDING_HOD'", (new_status, rejection_reason, request_id), commit=True)
        elif new_status == 'PENDING_MANAGER':
            # Use HODRejectionHandler for returning to manager
            from services.hod_rejection_handler import HODRejectionHandler
            HODRejectionHandler.reject_to_manager(request_id, hod_rejection_reason)
        else:
            query_db("UPDATE requests SET status = %s WHERE request_id = %s AND status = 'PENDING_HOD'", (new_status, request_id), commit=True)
        
        if new_status == 'APPROVED':
            action_text = "approved"
        elif new_status == 'REJECTED':
            action_text = "rejected"
        else:
            action_text = "returned to manager for review"
        flash(f"Request {request_id} has been {action_text}.", "success")
    except Exception as e:
        flash(f"Error updating request: {str(e)}", "danger")

    return redirect(url_for('main.hod_dashboard'))
# ============================================
# CERTIFICATE GENERATION ROUTES
# ============================================
import os
import base64
from datetime import datetime
from utils.pdf_generator import create_certificate
from utils.qr_generator import generate_qr_code, generate_file_hash, get_local_ip

# Output directories
BASE_OUTPUT = "outputs"
SIGN_FOLDER = os.path.join(BASE_OUTPUT, "signatures")
PDF_FOLDER = os.path.join(BASE_OUTPUT, "pdfs")
QR_FOLDER = os.path.join(BASE_OUTPUT, "qr")

# Ensure directories exist
os.makedirs(SIGN_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)


@main_blueprint.route('/hod/sign_certificate/<int:request_id>')
@role_required('hod')
def sign_certificate_page(request_id):
    """Show the certificate signing page for HOD"""
    # Get request and student details
    request_data = query_db("""
        SELECT r.*, s.name, s.usn, s.department, s.semester, s.email as student_email
        FROM requests r
        JOIN students s ON r.student_id = s.student_id
        WHERE r.request_id = %s AND r.status = 'PENDING_HOD'
    """, (request_id,), fetchone=True)
    
    if not request_data:
        flash("Request not found or not pending for approval.", "danger")
        return redirect(url_for('main.hod_dashboard'))
    
    # Get HOD name from users table
    hod_user = query_db("SELECT username FROM users WHERE user_id = %s", (session['user_id'],), fetchone=True)
    hod_name = hod_user['username'] if hod_user else 'Dr. C Narendra Babu'
    
    return render_template('hod_sign_certificate.html', request_data=request_data, hod_name=hod_name)


@main_blueprint.route('/hod/generate_certificate/<int:request_id>', methods=['POST'])
@role_required('hod')
def generate_certificate(request_id):
    """Generate certificate with HOD typed signature and QR code"""
    try:
        # Get request and student details
        request_data = query_db("""
            SELECT r.*, s.name, s.usn, s.department, s.semester, s.email as student_email, s.student_id
            FROM requests r
            JOIN students s ON r.student_id = s.student_id
            WHERE r.request_id = %s AND r.status = 'PENDING_HOD'
        """, (request_id,), fetchone=True)
        
        if not request_data:
            return {"error": "Request not found or not pending for approval."}, 400
        
        # Get HOD name from request (typed, not image)
        data = request.json
        if not data or 'hod_name' not in data:
            return {"error": "HOD name is required."}, 400
        
        hod_name = data.get('hod_name', 'Dr. C Narendra Babu')
        
        # Generate timestamp and certificate ID
        timestamp = int(datetime.now().timestamp())
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        certificate_id = f"CERT-{timestamp}"
        
        # Generate QR code with local IP
        host_ip = get_local_ip()
        qr_path = os.path.join(QR_FOLDER, f"qr_{timestamp}.png")
        verification_url = f"http://{host_ip}:5001/verify/{certificate_id}"
        generate_qr_code(verification_url, qr_path)
        
        # Generate PDF using new bonafide generator
        pdf_path = os.path.join(PDF_FOLDER, f"cert_{timestamp}.pdf")
        
        student_data = {
            'name': request_data.get('name'),
            'usn': request_data.get('usn'),
            'department': request_data.get('department'),
            'semester': request_data.get('semester'),
            'email': request_data.get('student_email')
        }
        
        # Import the new bonafide PDF generator
        from utils.bonafide_pdf_generator import create_bonafide_certificate
        
        create_bonafide_certificate(
            pdf_path,
            student_data,
            request_data,
            hod_name,
            certificate_id,
            qr_path
        )
        
        # Generate document hash
        document_hash = generate_file_hash(pdf_path)
        
        # Save certificate to database
        try:
            query_db("""
                INSERT INTO certificates 
                (certificate_id, request_id, student_id, student_name, department, 
                 request_type, pdf_path, qr_path, document_hash, verification_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                certificate_id,
                request_id,
                request_data.get('student_id'),
                request_data.get('name'),
                request_data.get('department'),
                request_data.get('request_type'),
                pdf_path,
                qr_path,
                document_hash,
                verification_url
            ), commit=True)
            
            # Update request with certificate_id and status
            query_db("""
                UPDATE requests SET status = 'APPROVED', certificate_id = %s 
                WHERE request_id = %s
            """, (certificate_id, request_id), commit=True)
            
        except Exception as e:
            return {"error": f"Database error: {str(e)}"}, 500
        
        return {"success": True, "certificate_id": certificate_id, "message": "Certificate generated successfully!"}
        
    except Exception as e:
        return {"error": str(e)}, 500


@main_blueprint.route('/hod/download_certificate/<int:request_id>')
@role_required('hod')
def hod_download_certificate(request_id):
    """HOD can view certificate details but NOT download"""
    cert = query_db("""
        SELECT * FROM certificates WHERE request_id = %s
    """, (request_id,), fetchone=True)
    
    if not cert:
        flash("Certificate not found.", "danger")
        return redirect(url_for('main.hod_dashboard'))
    
    # Just show the certificate details, don't download
    return render_template('certificate_details.html', certificate=cert)


@main_blueprint.route('/student/download_certificate/<int:request_id>')
@role_required('student')
def student_download_certificate(request_id):
    """Student can download their approved certificate"""
    student = query_db("SELECT * FROM students WHERE user_id=%s", (session['user_id'],), fetchone=True)
    
    if not student:
        flash("Student profile not found.", "danger")
        return redirect(url_for('main.student_dashboard'))
    
    # Verify this request belongs to the student
    request_data = query_db("""
        SELECT * FROM requests WHERE request_id = %s AND student_id = %s
    """, (request_id, student['student_id']), fetchone=True)
    
    if not request_data:
        flash("Request not found.", "danger")
        return redirect(url_for('main.student_dashboard'))
    
    if request_data.get('status') != 'APPROVED':
        flash("Certificate is not yet approved.", "danger")
        return redirect(url_for('main.student_dashboard'))
    
    cert = query_db("""
        SELECT * FROM certificates WHERE request_id = %s
    """, (request_id,), fetchone=True)
    
    if not cert or not cert.get('pdf_path'):
        flash("Certificate not found.", "danger")
        return redirect(url_for('main.student_dashboard'))
    
    return send_file(cert['pdf_path'], as_attachment=True)


@main_blueprint.route('/verify/<certificate_id>')
def verify_certificate(certificate_id):
    """Public verification endpoint - accessible via QR code"""
    cert = query_db("""
        SELECT c.*, r.reason, s.name, s.usn, s.department 
        FROM certificates c
        JOIN requests r ON c.request_id = r.request_id
        JOIN students s ON c.student_id = s.student_id
        WHERE c.certificate_id = %s
    """, (certificate_id,), fetchone=True)
    
    if not cert:
        return render_template('verify_certificate.html', valid=False, message="Invalid Certificate")
    
    return render_template('verify_certificate.html', 
                          valid=True, 
                          certificate=cert,
                          message="Certificate Verified")


# ============================================
# ADMIN ROUTES
# ============================================

@main_blueprint.route('/admin_dashboard')
@role_required('admin')
def admin_dashboard():
    """Admin dashboard with student management"""
    # Get all students
    students = query_db("""
        SELECT s.*, u.username 
        FROM students s
        JOIN users u ON s.user_id = u.user_id
        WHERE u.role = 'student'
        ORDER BY s.name
    """)
    
    # Get statistics
    stats = {
        'total_students': query_db("SELECT COUNT(*) as count FROM students", fetchone=True)['count']
    }
    
    return render_template('admin_dashboard.html', 
                          students=students, 
                          stats=stats,
                          new_student=session.pop('new_student', None))


@main_blueprint.route('/admin/add_student', methods=['POST'])
@role_required('admin')
def admin_add_student():
    """Add a new student"""
    import random
    
    try:
        # Get form data
        name = request.form.get('name')
        usn = request.form.get('usn')
        email = request.form.get('email')
        phone = request.form.get('phone')
        department = request.form.get('department')
        faculty = request.form.get('faculty')
        semester = request.form.get('semester')
        fee_status = request.form.get('fee_status')
        
        # Validate required fields
        if not all([name, usn, email, phone, department, faculty, semester, fee_status]):
            flash("All fields are required!", "danger")
            return redirect(url_for('main.admin_dashboard'))
        
        # Check if USN already exists
        existing = query_db("SELECT * FROM users WHERE username=%s", (usn,), fetchone=True)
        if existing:
            flash(f"Student with USN {usn} already exists!", "danger")
            return redirect(url_for('main.admin_dashboard'))
        
        # Generate 8-digit password
        password = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create user account
        user_id = query_db(
            """INSERT INTO users 
               (username, email, password, role, must_reset_password, profile_complete) 
               VALUES (%s, %s, %s, 'student', 1, 1)""",
            (usn, email, hashed_password),
            commit=True
        )
        
        # Create student record with phone and faculty
        query_db(
            """INSERT INTO students 
               (user_id, name, usn, email, phone, department, faculty, semester, fee_status, profile_complete) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 1)""",
            (user_id, name, usn, email, phone, department, faculty, semester, fee_status),
            commit=True
        )
        
        # Store credentials in session to display
        session['new_student'] = {
            'name': name,
            'usn': usn,
            'email': email,
            'phone': phone,
            'password': password
        }
        
        flash(f"Student {name} added successfully!", "success")
        
    except Exception as e:
        flash(f"Error adding student: {str(e)}", "danger")
    
    return redirect(url_for('main.admin_dashboard'))


@main_blueprint.route('/admin/remove_student/<int:student_id>', methods=['POST'])
@role_required('admin')
def admin_remove_student(student_id):
    """Remove a student (cascade delete)"""
    try:
        # Get student info first
        student = query_db("SELECT * FROM students WHERE student_id=%s", (student_id,), fetchone=True)
        
        if not student:
            flash("Student not found!", "danger")
            return redirect(url_for('main.admin_dashboard'))
        
        user_id = student['user_id']
        student_name = student['name']
        
        # Delete in correct order (due to foreign keys)
        # 1. Delete certificates
        query_db("DELETE FROM certificates WHERE request_id IN (SELECT request_id FROM requests WHERE student_id=%s)", (student_id,), commit=True)
        
        # 2. Delete agent decisions
        query_db("DELETE FROM agent_decisions WHERE request_id IN (SELECT request_id FROM requests WHERE student_id=%s)", (student_id,), commit=True)
        
        # 3. Delete requests
        query_db("DELETE FROM requests WHERE student_id=%s", (student_id,), commit=True)
        
        # 4. Delete student record
        query_db("DELETE FROM students WHERE student_id=%s", (student_id,), commit=True)
        
        # 5. Delete user account
        query_db("DELETE FROM users WHERE user_id=%s", (user_id,), commit=True)
        
        flash(f"Student {student_name} removed successfully. All their data has been deleted.", "success")
        
    except Exception as e:
        flash(f"Error removing student: {str(e)}", "danger")
    
    return redirect(url_for('main.admin_dashboard'))


@main_blueprint.route('/admin/sync_students', methods=['POST'])
@role_required('admin')
def admin_sync_students():
    """Trigger student sync from CollegeSchema"""
    from services.sync_service import SyncService
    
    try:
        sync = SyncService()
        result = sync.sync_new_students()
        
        # Store result in session to display on dashboard
        session['sync_result'] = result
        
        if result['synced'] > 0:
            flash(f"Successfully synced {result['synced']} students!", "success")
        elif result['skipped'] > 0:
            flash(f"All students already have accounts. Skipped {result['skipped']} students.", "info")
        else:
            flash("No new students found to sync.", "warning")
            
        if result['errors']:
            flash(f"Encountered {len(result['errors'])} errors during sync.", "warning")
            
    except Exception as e:
        flash(f"Error during sync: {str(e)}", "danger")
    
    return redirect(url_for('main.admin_dashboard'))


@main_blueprint.route('/admin/sync_log/<int:log_id>')
@role_required('admin')
def admin_view_sync_log(log_id):
    """View detailed sync log"""
    import json
    
    log = query_db("SELECT * FROM sync_log WHERE id=%s", (log_id,), fetchone=True)
    
    if not log:
        flash("Sync log not found.", "danger")
        return redirect(url_for('main.admin_dashboard'))
    
    # Parse JSON fields
    credentials = json.loads(log.get('credentials_generated', '[]'))
    errors = json.loads(log.get('errors', '[]'))
    
    return render_template('admin_sync_log_detail.html', 
                          log=log, 
                          credentials=credentials, 
                          errors=errors)