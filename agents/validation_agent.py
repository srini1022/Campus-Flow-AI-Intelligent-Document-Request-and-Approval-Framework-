"""
True AI Validation Agent
Advanced intelligent agent with contextual understanding, pattern recognition,
fraud detection, and adaptive decision making capabilities.
"""

import re
import json
from datetime import datetime
from database import query_db


class ValidationAgent:
    """True AI Agent for intelligent student request validation"""
    
    def __init__(self):
        self.college_db_name = "CollegeSchema"
        self.college_table = "college_students"
        self.base_threshold = 89  # Scores 89+ route to HOD
        
        # AI-Enhanced Scoring System (5 layers)
        self.weights = {
            'completeness': 18,      # Data completeness
            'database_match': 25,    # Database verification
            'consistency': 15,       # Internal consistency
            'format_validity': 12,   # Format validation
            'contextual_intelligence': 20,  # AI reasoning layer
            'fraud_detection': 10    # Security layer
        }
        
        # Core validation fields
        self.required_fields = ['name', 'usn', 'email', 'phone', 'department']
        self.form_fields = ['telephone', 'pin_code', 'form_email', 'register_number', 'course', 'faculty', 'batch', 'study_mode']
        
        # Format validation patterns
        self.format_rules = {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\d{10,11}$',
            'usn': r'^[A-Z0-9]{10,15}$',
            'telephone': r'^\d{10,11}$',
            'pin_code': r'^\d{6}$',
            'form_email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'register_number': r'^[A-Z0-9]{10,15}$',
            'batch': r'^\d{4}(-\d{4})?$',
        }
        
        
        # AI Knowledge Base - Valid institutional data
        self.knowledge_base = {
            'departments': [
                'computer science', 'cse', 'computer science and engineering',
                'electronics and communication', 'ece', 'electronics and communication engineering',
                'mechanical engineering', 'me', 'mechanical',
                'civil engineering', 'ce', 'civil',
                'electrical and electronics', 'eee', 'electrical and electronics engineering',
                'information science', 'ise', 'information science and engineering',
                'biotechnology', 'bt', 'biotech',
                'chemical engineering', 'che', 'chemical'
            ],
            'courses': [
                'computer science', 'computer science and engineering', 'cse',
                'electronics and communication', 'electronics and communication engineering', 'ece',
                'mechanical engineering', 'mechanical', 'me',
                'civil engineering', 'civil', 'ce',
                'electrical and electronics', 'electrical and electronics engineering', 'electrical', 'eee',
                'information science', 'information science and engineering', 'ise',
                'biotechnology', 'biotech', 'bt',
                'chemical engineering', 'chemical', 'che',
                'bachelor of engineering', 'be', 'b.e.',
                'bachelor of technology', 'btech', 'b.tech'
            ],
            'faculties': [
                'fet',    # Faculty of Engineering and Technology
                'fadms',  # Faculty of Administration and Management Studies
                'fds'     # Faculty of Data Science
            ],
            'study_modes': ['full time', 'part time', 'distance', 'online']
        }
        
        # AI Pattern Recognition - Purpose detection
        self.purpose_patterns = {
            'visa_immigration': {
                'keywords': ['visa', 'passport', 'immigration', 'embassy', 'consulate', 'travel', 'abroad'],
                'urgency_weight': 1.2,
                'legitimacy_boost': 2
            },
            'scholarship': {
                'keywords': ['scholarship', 'financial aid', 'fee concession', 'grant', 'merit', 'need based'],
                'urgency_weight': 1.0,
                'legitimacy_boost': 1
            },
            'employment': {
                'keywords': ['job', 'employment', 'company', 'interview', 'placement', 'career', 'work'],
                'urgency_weight': 1.1,
                'legitimacy_boost': 1
            },
            'higher_studies': {
                'keywords': ['masters', 'phd', 'higher studies', 'university admission', 'graduate', 'research'],
                'urgency_weight': 0.9,
                'legitimacy_boost': 2
            },
            'bank_loan': {
                'keywords': ['loan', 'bank', 'education loan', 'finance', 'credit', 'emi'],
                'urgency_weight': 1.0,
                'legitimacy_boost': 1
            },
            'internship': {
                'keywords': ['internship', 'training', 'industrial training', 'summer training', 'project'],
                'urgency_weight': 0.8,
                'legitimacy_boost': 1
            }
        }
        
        # AI Fraud Detection Patterns
        self.fraud_indicators = {
            'high_risk': [
                r'fake|fraud|duplicate|copy|forge',
                r'urgent.*money|cash.*urgent|payment.*urgent',
                r'help.*friend|someone else|not.*me',
                r'lost.*original|misplaced.*certificate|stolen'
            ],
            'medium_risk': [
                r'very urgent|extremely urgent|emergency',
                r'deadline.*today|need.*today|asap',
                r'multiple.*certificates|many.*copies'
            ],
            'suspicious_language': [
                r'^.{1,15}$',  # Too short
                r'(.)\1{4,}',  # Repeated characters
                r'[^a-zA-Z0-9\s.,!?-]',  # Special characters
            ]
        }
        
        # AI Urgency Detection
        self.urgency_indicators = {
            'critical': ['today', 'immediately', 'asap', 'emergency', 'deadline today'],
            'high': ['urgent', 'soon', 'this week', 'deadline', 'interview tomorrow'],
            'medium': ['next week', 'within days', 'soon as possible'],
            'low': ['when possible', 'no rush', 'general purpose', 'routine']
        }
        
        # AI Learning - Historical patterns (simulated)
        self.historical_patterns = {
            'department_purpose_correlation': {
                'computer science': ['visa', 'employment', 'higher_studies'],
                'mechanical': ['employment', 'higher_studies'],
                'civil': ['employment', 'bank_loan']
            },
            'seasonal_patterns': {
                'visa_peak_months': [3, 4, 5, 8, 9],  # March-May, Aug-Sep
                'scholarship_months': [6, 7, 11, 12],  # June-July, Nov-Dec
                'job_months': [1, 2, 6, 7, 8, 9]      # Jan-Feb, June-Sep
            }
        }
    
    def validate_request(self, request_data):
        """
        AI-Powered Validation Pipeline
        6-Layer intelligent analysis with contextual understanding
        """
        print(f"\n{'='*70}")
        print(f"🤖 AI AGENT VALIDATION FOR: {request_data.get('name', 'Unknown')}")
        print(f"{'='*70}\n")
        
        # Initialize AI analysis containers
        issues = {'critical': [], 'warning': [], 'info': []}
        ai_insights = {}
        layer_scores = {}
        
        # Layer 1: Data Completeness Analysis
        layer_scores['completeness'] = self._analyze_completeness(request_data, issues, ai_insights)
        
        # Layer 2: Database Intelligence Matching
        student_record = self._get_student_record(request_data.get('usn'))
        layer_scores['database_match'] = self._analyze_database_match(request_data, student_record, issues, ai_insights)
        
        # Layer 3: Internal Consistency Intelligence
        layer_scores['consistency'] = self._analyze_consistency(request_data, student_record, issues, ai_insights)
        
        # Layer 4: Format Validation Intelligence
        layer_scores['format_validity'] = self._analyze_format_validity(request_data, issues, ai_insights)
        
        # Layer 5: Contextual Intelligence (AI Core)
        layer_scores['contextual_intelligence'] = self._analyze_contextual_intelligence(request_data, issues, ai_insights)
        
        # Layer 6: Fraud Detection Intelligence
        layer_scores['fraud_detection'] = self._analyze_fraud_patterns(request_data, issues, ai_insights)
        
        # AI Decision Engine
        total_score = sum(layer_scores.values())
        total_score = min(100, max(0, total_score))
        
        # Intelligent routing decision
        decision = self._make_intelligent_decision(total_score, issues, ai_insights, request_data)
        
        # Prepare AI response
        response = {
            'score': total_score,
            'status': decision['status'],
            'destination': decision['destination'],
            'reason': decision['reason'],
            'ai_insights': ai_insights,
            'layer_scores': layer_scores,
            'intelligence_level': 'Advanced AI Agent with Contextual Understanding',
            'issues': issues,
            'confidence': decision.get('confidence', 85)
        }
        
        self._display_ai_results(response, request_data)
        return response
    
    def _analyze_completeness(self, data, issues, ai_insights):
        """Layer 1: AI-Enhanced Completeness Analysis"""
        print("🔍 Layer 1: AI Completeness Analysis")
        
        filled_fields = 0
        critical_missing = []
        optional_missing = []
        
        # Analyze required fields
        for field in self.required_fields:
            if data.get(field) and str(data.get(field)).strip():
                filled_fields += 1
                print(f"  ✅ {field}: Present")
            else:
                critical_missing.append(field)
                print(f"  ❌ {field}: Missing (CRITICAL)")
                issues['critical'].append(f"Missing critical field: {field}")
        
        # Analyze optional fields
        for field in self.form_fields:
            if data.get(field) and str(data.get(field)).strip():
                filled_fields += 1
                print(f"  ✅ {field}: Present")
            else:
                optional_missing.append(field)
                print(f"  ⚠️  {field}: Missing (optional)")
                issues['warning'].append(f"Missing optional field: {field}")
        
        # AI Insight: Completeness quality assessment
        total_fields = len(self.required_fields) + len(self.form_fields)
        completeness_ratio = filled_fields / total_fields
        
        if completeness_ratio >= 0.9:
            quality = "Excellent"
        elif completeness_ratio >= 0.7:
            quality = "Good"
        elif completeness_ratio >= 0.5:
            quality = "Fair"
        else:
            quality = "Poor"
        
        ai_insights['completeness_analysis'] = {
            'filled_fields': filled_fields,
            'total_fields': total_fields,
            'completeness_ratio': completeness_ratio,
            'quality_assessment': quality,
            'critical_missing': critical_missing,
            'optional_missing': optional_missing
        }
        
        score = (completeness_ratio * self.weights['completeness'])
        print(f"  🎯 AI Assessment: {quality} ({completeness_ratio:.1%} complete)")
        print(f"  📊 Score: {score:.1f}/{self.weights['completeness']}\n")
        
        return score
    
    def _get_student_record(self, usn):
        """Enhanced database lookup with AI logging"""
        if not usn:
            return None
        
        try:
            # Primary lookup in main students table
            record = query_db(
                "SELECT * FROM students WHERE usn = %s",
                (usn,),
                fetchone=True
            )
            
            # Fallback to CollegeSchema if available
            if not record:
                try:
                    record = query_db(
                        f"SELECT * FROM {self.college_db_name}.{self.college_table} WHERE usn = %s",
                        (usn,),
                        fetchone=True
                    )
                except Exception:
                    pass
            
            return record
        except Exception as e:
            print(f"  ⚠️  Database query error: {e}")
            return None
    
    def _analyze_database_match(self, data, student_record, issues, ai_insights):
        """Layer 2: AI Database Intelligence Matching"""
        print("🔍 Layer 2: AI Database Intelligence")
        
        if not student_record:
            print(f"  ❌ USN {data.get('usn')} not found in database")
            issues['critical'].append(f"USN {data.get('usn')} not found in database")
            ai_insights['database_analysis'] = {
                'record_found': False,
                'match_quality': 'No Record',
                'matching_fields': 0,
                'total_fields': len(self.required_fields)
            }
            print(f"  📊 Score: 0/{self.weights['database_match']}\n")
            return 0
        
        print(f"  ✅ USN {data.get('usn')} found in database")
        
        matches = 0
        mismatches = []
        
        # AI-enhanced field matching
        for field in self.required_fields:
            submitted = str(data.get(field, '')).lower().strip()
            database = str(student_record.get(field, '')).lower().strip()
            
            if submitted == database:
                matches += 1
                print(f"  ✅ {field}: Perfect match")
            elif database == '' or database == 'none':
                matches += 0.5  # Partial credit for missing database data
                print(f"  ⚠️  {field}: Database empty, submitted: {data.get(field)}")
                issues['info'].append(f"{field} not in database, using submitted value")
            else:
                mismatches.append({
                    'field': field,
                    'submitted': data.get(field),
                    'database': student_record.get(field)
                })
                print(f"  ❌ {field}: Mismatch (submitted: {data.get(field)}, database: {student_record.get(field)})")
                issues['warning'].append(f"{field} mismatch: {data.get(field)} vs {student_record.get(field)}")
        
        # AI match quality assessment
        match_ratio = matches / len(self.required_fields)
        if match_ratio >= 0.9:
            match_quality = "Excellent"
        elif match_ratio >= 0.7:
            match_quality = "Good"
        elif match_ratio >= 0.5:
            match_quality = "Fair"
        else:
            match_quality = "Poor"
        
        ai_insights['database_analysis'] = {
            'record_found': True,
            'matching_fields': matches,
            'total_fields': len(self.required_fields),
            'match_ratio': match_ratio,
            'match_quality': match_quality,
            'mismatches': mismatches
        }
        
        score = (match_ratio * self.weights['database_match'])
        print(f"  🎯 AI Assessment: {match_quality} match ({match_ratio:.1%})")
        print(f"  📊 Score: {score:.1f}/{self.weights['database_match']}\n")
        
        return score
    
    def _analyze_consistency(self, data, student_record, issues, ai_insights):
        """Layer 3: AI Internal Consistency Analysis"""
        print("🔍 Layer 3: AI Consistency Intelligence")
        
        consistency_score = self.weights['consistency']
        inconsistencies = []
        
        # Cross-field consistency checks
        if data.get('email') and data.get('form_email'):
            if data.get('email').lower() != data.get('form_email').lower():
                inconsistencies.append("Email fields don't match")
                consistency_score -= 3
                print(f"  ⚠️  Email inconsistency detected")
        
        if data.get('usn') and data.get('register_number'):
            if data.get('usn').upper() != data.get('register_number').upper():
                inconsistencies.append("USN and Register Number don't match")
                consistency_score -= 3
                print(f"  ⚠️  USN/Register number inconsistency")
        
        # Department-Course consistency
        dept = str(data.get('department', '')).lower()
        course = str(data.get('course', '')).lower()
        if dept and course:
            if not any(d in course for d in dept.split()):
                inconsistencies.append("Department and Course may be inconsistent")
                consistency_score -= 2
                print(f"  ⚠️  Department-Course inconsistency detected")
        
        # Database consistency (if record exists)
        if student_record:
            if data.get('department') and student_record.get('department'):
                if data.get('department').upper() != student_record.get('department').upper():
                    inconsistencies.append("Department doesn't match database")
                    consistency_score -= 5
                    print(f"  ❌ Database department mismatch")
        
        consistency_level = "High" if len(inconsistencies) == 0 else "Medium" if len(inconsistencies) <= 2 else "Low"
        
        ai_insights['consistency_analysis'] = {
            'inconsistencies_found': len(inconsistencies),
            'inconsistency_details': inconsistencies,
            'consistency_level': consistency_level,
            'score_deduction': self.weights['consistency'] - consistency_score
        }
        
        if len(inconsistencies) == 0:
            print(f"  ✅ No inconsistencies detected")
        else:
            for inc in inconsistencies:
                issues['warning'].append(inc)
        
        print(f"  🎯 AI Assessment: {consistency_level} consistency")
        print(f"  📊 Score: {consistency_score:.1f}/{self.weights['consistency']}\n")
        
        return consistency_score
    
    def _check_completeness(self, data, issues, details):
        """Check data completeness (0-25 points)"""
        print("✓ Layer 1: Completeness Check")
        score = 0
        filled_fields = 0
        
        # Check core required fields
        all_required = self.required_fields + self.form_fields
        
        for field in all_required:
            if data.get(field) and str(data.get(field)).strip():
                filled_fields += 1
                print(f"  ✅ {field}: Present")
            else:
                print(f"  ❌ {field}: Missing or empty")
                if field in self.required_fields:
                    issues['critical'].append(f"Missing required field: {field}")
                else:
                    issues['warning'].append(f"Missing form field: {field}")
        
        # Calculate completeness score based on all fields
        completeness_percentage = (filled_fields / len(all_required)) * 100
        score = (completeness_percentage / 100) * self.weights['completeness']
        
        details['completeness'] = {
            'filled_fields': filled_fields,
            'total_fields': len(all_required),
            'percentage': completeness_percentage,
            'score': score
        }
        
        print(f"  Score: {score}/{self.weights['completeness']} pts\n")
        return score
    
    def _get_college_record(self, usn):
        """Get student record from students table"""
        if not usn:
            return None
        
        try:
            # First try to get from aifinal.students (where admin adds students)
            record = query_db(
                "SELECT * FROM students WHERE usn = %s",
                (usn,),
                fetchone=True
            )
            
            # If not found in aifinal.students, try CollegeSchema (for pre-registration sync)
            if not record:
                try:
                    record = query_db(
                        f"SELECT * FROM {self.college_db_name}.{self.college_table} WHERE usn = %s",
                        (usn,),
                        fetchone=True
                    )
                except Exception:
                    pass  # CollegeSchema might not exist in all environments
            
            return record
        except Exception as e:
            print(f"  Error querying student database: {e}")
            return None
    
    def _check_matches(self, data, college_record, issues, details):
        """Check how many fields match database (0-40 points)"""
        print("✓ Layer 2: Database Verification")
        score = 0
        matches = 0
        
        if not college_record:
            print(f"  ❌ USN {data.get('usn')} not found in student database")
            issues['critical'].append(f"USN {data.get('usn')} not found in database")
            details['matches'] = {
                'matching_fields': 0,
                'total_fields': len(self.required_fields),
                'percentage': 0,
                'score': 0
            }
            print(f"  Score: 0/{self.weights['matches']} pts\n")
            return 0
        
        print(f"  ✅ USN {data.get('usn')} found in database")
        
        # Compare core fields with database
        for field in self.required_fields:
            submitted_value = str(data.get(field, '')).lower().strip()
            college_value = str(college_record.get(field, '')).lower().strip()
            
            if submitted_value == college_value:
                matches += 1
                print(f"  ✅ {field}: Matches")
            else:
                print(f"  ⚠️  {field}: Mismatch (submitted: {data.get(field)}, database: {college_record.get(field)})")
                issues['warning'].append(f"{field} mismatch: {data.get(field)} vs {college_record.get(field)}")
        
        # Check form fields for consistency (additional validation)
        form_email = data.get('form_email', '').lower().strip()
        profile_email = data.get('email', '').lower().strip()
        if form_email and profile_email and form_email != profile_email:
            print(f"  ⚠️  form_email vs profile email: Different ({data.get('form_email')} vs {data.get('email')})")
            issues['warning'].append(f"Form email differs from profile email")
            # Reduce score for inconsistent emails
            matches -= 0.5
        
        # Check register_number vs USN
        register_number = str(data.get('register_number', '')).lower().strip()
        usn = str(data.get('usn', '')).lower().strip()
        if register_number and usn and register_number != usn:
            print(f"  ⚠️  register_number vs USN: Different ({data.get('register_number')} vs {data.get('usn')})")
            issues['warning'].append(f"Register number differs from USN")
            matches -= 0.5
        
        # Check course vs department consistency
        course = str(data.get('course', '')).lower().strip()
        department = str(data.get('department', '')).lower().strip()
        if course and department:
            # Simple check - if course contains department name or vice versa
            if department not in course and course not in department:
                print(f"  ⚠️  course vs department: Potentially inconsistent ({data.get('course')} vs {data.get('department')})")
                issues['warning'].append(f"Course and department may be inconsistent")
                matches -= 0.5
        
        # Calculate matches score (ensure it doesn't go below 0)
        matches = max(0, matches)
        matches_percentage = (matches / len(self.required_fields)) * 100
        score = (matches_percentage / 100) * self.weights['matches']
        
        details['matches'] = {
            'matching_fields': matches,
            'total_fields': len(self.required_fields),
            'percentage': matches_percentage,
            'score': score
        }
        
        print(f"  Score: {score}/{self.weights['matches']} pts\n")
        return score
    
    def _check_consistency(self, data, college_record, issues, details):
        """Check for data consistency (0-20 points)"""
        print("✓ Layer 3: Consistency Check")
        score = self.weights['consistency']
        discrepancies = []
        
        if not college_record:
            score = 0
            details['consistency'] = {
                'discrepancies': 0,
                'score': 0
            }
            print(f"  ⚠️  Cannot check consistency (no college record)")
            print(f"  Score: 0/{self.weights['consistency']} pts\n")
            return 0
        
        # Check for contradictions
        if data.get('department') and college_record.get('department'):
            if data.get('department').upper() != college_record.get('department').upper():
                discrepancies.append(f"Department mismatch")
                score -= 5
        
        if not discrepancies:
            print(f"  ✅ No discrepancies found")
        else:
            print(f"  ⚠️  Discrepancies: {', '.join(discrepancies)}")
            issues['warning'].extend(discrepancies)
        
        details['consistency'] = {
            'discrepancies': len(discrepancies),
            'score': score
        }
        
        print(f"  Score: {score}/{self.weights['consistency']} pts\n")
        return score
    
    def _check_valid_data(self, data, issues, details):
        """Check if data formats are valid (0-15 points)"""
        print("✓ Layer 4: Valid Data Check")
        score = 0
        valid_count = 0
        total_format_checks = 0
        
        # Check all fields that have format rules
        for field, pattern in self.format_rules.items():
            if data.get(field):
                total_format_checks += 1
                if re.match(pattern, str(data.get(field))):
                    valid_count += 1
                    print(f"  ✅ {field} format valid")
                else:
                    print(f"  ❌ {field} format invalid: {data.get(field)}")
                    issues['critical'].append(f"Invalid {field} format: {data.get(field)}")
        
        # Check department against whitelist
        if data.get('department'):
            total_format_checks += 1
            dept_lower = str(data.get('department')).lower().strip()
            if dept_lower in self.valid_departments:
                valid_count += 1
                print(f"  ✅ department valid: {data.get('department')}")
            else:
                print(f"  ❌ department invalid: {data.get('department')}")
                issues['critical'].append(f"Invalid department: {data.get('department')} (not in approved list)")
        
        # Check course against department (should be similar)
        if data.get('course'):
            total_format_checks += 1
            course_lower = str(data.get('course')).lower().strip()
            # Course should contain valid department keywords
            is_valid_course = any(dept in course_lower for dept in self.valid_departments)
            if is_valid_course:
                valid_count += 1
                print(f"  ✅ course valid: {data.get('course')}")
            else:
                print(f"  ❌ course invalid: {data.get('course')}")
                issues['critical'].append(f"Invalid course: {data.get('course')} (not recognized)")
        
        # Check faculty against whitelist
        if data.get('faculty'):
            total_format_checks += 1
            faculty_lower = str(data.get('faculty')).lower().strip()
            if faculty_lower in self.valid_faculties:
                valid_count += 1
                print(f"  ✅ faculty valid: {data.get('faculty')}")
            else:
                print(f"  ❌ faculty invalid: {data.get('faculty')}")
                issues['critical'].append(f"Invalid faculty: {data.get('faculty')} (not in approved list)")
        
        # Check study mode against whitelist
        if data.get('study_mode'):
            total_format_checks += 1
            mode_lower = str(data.get('study_mode')).lower().strip()
            if mode_lower in self.valid_study_modes:
                valid_count += 1
                print(f"  ✅ study_mode valid: {data.get('study_mode')}")
            else:
                print(f"  ❌ study_mode invalid: {data.get('study_mode')}")
                issues['critical'].append(f"Invalid study mode: {data.get('study_mode')} (must be Full Time, Part Time, Distance, or Online)")
        
        # Calculate score based on valid formats
        if total_format_checks > 0:
            score = (valid_count / total_format_checks) * self.weights['valid_data']
        
        details['valid_data'] = {
            'valid_fields': valid_count,
            'total_fields': total_format_checks,
            'score': score
        }
        
        print(f"  Score: {score}/{self.weights['valid_data']} pts\n")
        return score
    
    def _make_decision(self, score, issues):
        """Make routing decision based on score"""
        critical_issues = len(issues['critical'])
        warning_issues = len(issues['warning'])
        
        # CANCEL if there are critical issues (missing fields, USN not found, etc.)
        if critical_issues > 0:
            reason_parts = []
            for issue in issues['critical']:
                reason_parts.append(f"• {issue}")
            
            return {
                'status': 'cancelled',
                'destination': 'CANCELLED',
                'reason': f'Request cancelled due to {critical_issues} critical issue(s):\n' + '\n'.join(reason_parts)
            }
        
        # AUTO-APPROVE to HOD if score >= 90 and no critical issues
        if score >= self.score_threshold:
            return {
                'status': 'auto_approved',
                'destination': 'HOD',
                'reason': f'Score {score}/100 - All data verified and complete. Sending directly to HOD.'
            }
        
        # ROUTE TO MANAGER if score < 90 but no critical issues
        else:
            reason_parts = [f'Score {score}/100']
            if warning_issues > 0:
                reason_parts.append(f'{warning_issues} warning(s)')
            
            return {
                'status': 'transferred',
                'destination': 'MANAGER',
                'reason': f'{", ".join(reason_parts)} - Needs manager review.'
            }
    
    def save_validation_result(self, request_id, validation_result):
        """Save validation result to database"""
        try:
            query_db(
                """
                INSERT INTO validation_results 
                (request_id, validation_score, validation_status, agent_reasoning, validation_details)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    request_id,
                    validation_result['score'],
                    validation_result['status'],
                    validation_result['reason'],
                    json.dumps(validation_result['details'])
                ),
                commit=True
            )
            
            # Also save to agent_decisions
            query_db(
                """
                INSERT INTO agent_decisions 
                (request_id, decision_type, decision_reason, score, issues_found)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    request_id,
                    'send_to_hod' if validation_result['destination'] == 'HOD' else 'send_to_manager',
                    validation_result['reason'],
                    validation_result['score'],
                    json.dumps(validation_result['issues'])
                ),
                commit=True
            )
            
            # Update request status
            new_status = 'PENDING_HOD' if validation_result['destination'] == 'HOD' else 'PENDING_MANAGER'
            query_db(
                """
                UPDATE requests 
                SET agent_score = %s, routed_by = %s, routed_at = %s, status = %s
                WHERE request_id = %s
                """,
                (
                    validation_result['score'],
                    'AGENT',
                    datetime.now(),
                    new_status,
                    request_id
                ),
                commit=True
            )
            
            print(f"✅ Validation result saved to database")
            return True
            
        except Exception as e:
            print(f"❌ Error saving validation result: {e}")
            return False
    def _analyze_format_validity(self, data, issues, ai_insights):
        """Layer 4: AI Format Validation Intelligence"""
        print("🔍 Layer 4: AI Format Validation")
        
        valid_formats = 0
        invalid_formats = []
        total_checks = 0
        
        # Format pattern validation
        for field, pattern in self.format_rules.items():
            if data.get(field):
                total_checks += 1
                if re.match(pattern, str(data.get(field))):
                    valid_formats += 1
                    print(f"  ✅ {field}: Valid format")
                else:
                    invalid_formats.append({
                        'field': field,
                        'value': data.get(field),
                        'expected_pattern': 'Valid format required'
                    })
                    print(f"  ❌ {field}: Invalid format - {data.get(field)}")
                    issues['critical'].append(f"Invalid {field} format: {data.get(field)}")
        
        # STRICT VALIDATION: Detect email format in wrong fields
        email_pattern = r'@'
        
        # Check telephone field (should be digits only, not email)
        if data.get('telephone') and '@' in str(data.get('telephone')):
            total_checks += 1
            invalid_formats.append({
                'field': 'telephone',
                'value': data.get('telephone'),
                'expected_pattern': 'Phone number (digits only)'
            })
            print(f"  ❌ telephone: Contains email format - {data.get('telephone')}")
            issues['critical'].append(f"Invalid telephone: contains email format ({data.get('telephone')})")
        
        # Check batch field (should be YYYY or YYYY-YYYY, not email)
        if data.get('batch'):
            total_checks += 1
            batch_value = str(data.get('batch')).strip()
            if '@' in batch_value:
                invalid_formats.append({
                    'field': 'batch',
                    'value': data.get('batch'),
                    'expected_pattern': 'Year format (YYYY or YYYY-YYYY)'
                })
                print(f"  ❌ batch: Contains email format - {data.get('batch')}")
                issues['critical'].append(f"Invalid batch: contains email format ({data.get('batch')})")
            elif not re.match(r'^\d{4}(-\d{4})?$', batch_value):
                invalid_formats.append({
                    'field': 'batch',
                    'value': data.get('batch'),
                    'expected_pattern': 'Year format (YYYY or YYYY-YYYY)'
                })
                print(f"  ❌ batch: Invalid format - {data.get('batch')}")
                issues['critical'].append(f"Invalid batch format: {data.get('batch')} (expected YYYY or YYYY-YYYY)")
            else:
                valid_formats += 1
                print(f"  ✅ batch: Valid format - {data.get('batch')}")
        
        # Check letter body (minimum 20 characters, not just an email)
        # Check both 'reason' and 'letter_body' fields
        letter_body = str(data.get('reason', data.get('letter_body', ''))).strip()
        if letter_body:
            total_checks += 1
            # Check if letter body is just an email address
            if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', letter_body):
                invalid_formats.append({
                    'field': 'letter_body',
                    'value': letter_body,
                    'expected_pattern': 'Proper explanation (not just email)'
                })
                print(f"  ❌ letter_body: Just an email address - {letter_body}")
                issues['critical'].append(f"Invalid letter body: just an email address ({letter_body})")
            elif len(letter_body) < 20:
                invalid_formats.append({
                    'field': 'letter_body',
                    'value': letter_body,
                    'expected_pattern': 'Minimum 20 characters'
                })
                print(f"  ❌ letter_body: Too short ({len(letter_body)} chars) - {letter_body}")
                issues['critical'].append(f"Letter body too short: {len(letter_body)} characters (minimum 20)")
            else:
                valid_formats += 1
                print(f"  ✅ letter_body: Valid length ({len(letter_body)} chars)")
        
        # Knowledge base validation
        knowledge_checks = 0
        knowledge_valid = 0
        
        # Department validation
        if data.get('department'):
            knowledge_checks += 1
            dept_lower = str(data.get('department')).lower().strip()
            if dept_lower in self.knowledge_base['departments']:
                knowledge_valid += 1
                print(f"  ✅ department: Valid - {data.get('department')}")
            else:
                invalid_formats.append({
                    'field': 'department',
                    'value': data.get('department'),
                    'expected_pattern': 'Must be valid department'
                })
                print(f"  ❌ department: Invalid - {data.get('department')}")
                issues['critical'].append(f"Invalid department: {data.get('department')}")
        
        # Faculty validation
        if data.get('faculty'):
            knowledge_checks += 1
            faculty_lower = str(data.get('faculty')).lower().strip()
            if faculty_lower in self.knowledge_base['faculties']:
                knowledge_valid += 1
                print(f"  ✅ faculty: Valid - {data.get('faculty')}")
            else:
                invalid_formats.append({
                    'field': 'faculty',
                    'value': data.get('faculty'),
                    'expected_pattern': 'Must be FET, FADMS, or FDS'
                })
                print(f"  ❌ faculty: Invalid - {data.get('faculty')}")
                issues['critical'].append(f"Invalid faculty: {data.get('faculty')} (must be FET, FADMS, or FDS)")
        
        # Course validation
        if data.get('course'):
            knowledge_checks += 1
            course_lower = str(data.get('course')).lower().strip()
            if course_lower in self.knowledge_base['courses']:
                knowledge_valid += 1
                print(f"  ✅ course: Valid - {data.get('course')}")
            else:
                invalid_formats.append({
                    'field': 'course',
                    'value': data.get('course'),
                    'expected_pattern': 'Must be valid course name'
                })
                print(f"  ❌ course: Invalid - {data.get('course')}")
                issues['critical'].append(f"Invalid course: {data.get('course')}")
        
        # Study mode validation
        if data.get('study_mode'):
            knowledge_checks += 1
            mode_lower = str(data.get('study_mode')).lower().strip()
            if mode_lower in self.knowledge_base['study_modes']:
                knowledge_valid += 1
                print(f"  ✅ study_mode: Valid - {data.get('study_mode')}")
            else:
                invalid_formats.append({
                    'field': 'study_mode',
                    'value': data.get('study_mode'),
                    'expected_pattern': 'Must be Full Time, Part Time, Distance, or Online'
                })
                print(f"  ❌ study_mode: Invalid - {data.get('study_mode')}")
                issues['critical'].append(f"Invalid study mode: {data.get('study_mode')}")
        
        # Calculate combined score
        total_validation_checks = total_checks + knowledge_checks
        total_valid = valid_formats + knowledge_valid
        
        if total_validation_checks > 0:
            validity_ratio = total_valid / total_validation_checks
            score = validity_ratio * self.weights['format_validity']
        else:
            validity_ratio = 0
            score = 0
        
        validity_level = "Excellent" if validity_ratio >= 0.9 else "Good" if validity_ratio >= 0.7 else "Poor"
        
        ai_insights['format_analysis'] = {
            'total_checks': total_validation_checks,
            'valid_formats': total_valid,
            'invalid_formats': invalid_formats,
            'validity_ratio': validity_ratio,
            'validity_level': validity_level
        }
        
        print(f"  🎯 AI Assessment: {validity_level} format validity ({validity_ratio:.1%})")
        print(f"  📊 Score: {score:.1f}/{self.weights['format_validity']}\n")
        
        return score
    
    def _analyze_contextual_intelligence(self, data, issues, ai_insights):
        """Layer 5: AI Contextual Intelligence (Core AI Layer)"""
        print("🔍 Layer 5: AI Contextual Intelligence")
        
        # Get text from either 'reason' or 'letter_body' field
        letter_body = str(data.get('reason', data.get('letter_body', ''))).lower().strip()
        context_score = self.weights['contextual_intelligence']
        
        # Purpose Detection AI
        purpose_analysis = self._detect_purpose_ai(letter_body)
        print(f"  🎯 Purpose detected: {purpose_analysis['purpose']} (confidence: {purpose_analysis['confidence']:.1%})")
        
        # Urgency Analysis AI
        urgency_analysis = self._detect_urgency_ai(letter_body)
        print(f"  ⏰ Urgency level: {urgency_analysis['level']} (score: {urgency_analysis['score']}/10)")
        
        # Language Quality AI - DISABLED (too strict, not needed)
        # language_analysis = self._analyze_language_quality_ai(letter_body)
        # print(f"  📝 Language quality: {language_analysis['quality']} (score: {language_analysis['score']}/10)")
        language_analysis = {'quality': 'good', 'score': 7}  # Default to good quality
        
        # Contextual Consistency AI
        consistency_analysis = self._analyze_contextual_consistency_ai(data, purpose_analysis['purpose'])
        print(f"  🔗 Context consistency: {consistency_analysis['level']}")
        
        # Seasonal Pattern AI
        seasonal_analysis = self._analyze_seasonal_patterns_ai(purpose_analysis['purpose'])
        print(f"  📅 Seasonal relevance: {seasonal_analysis['relevance']}")
        
        # AI Score Adjustments
        if purpose_analysis['confidence'] >= 0.8:
            context_score += 2
            issues['info'].append(f"High confidence purpose detection: {purpose_analysis['purpose']}")
        
        if urgency_analysis['level'] == 'critical' and purpose_analysis['purpose'] in ['visa_immigration', 'employment']:
            context_score += 3
            issues['info'].append("Critical urgency for legitimate purpose - priority handling")
        
        # Language quality check - DISABLED (too strict)
        # if language_analysis['score'] < 4:
        #     context_score -= 3
        #     issues['warning'].append("Poor language quality may indicate issues")
        
        if consistency_analysis['level'] == 'inconsistent':
            context_score -= 4
            issues['warning'].append("Contextual inconsistencies detected")
        
        ai_insights['contextual_intelligence'] = {
            'purpose_analysis': purpose_analysis,
            'urgency_analysis': urgency_analysis,
            'language_analysis': language_analysis,
            'consistency_analysis': consistency_analysis,
            'seasonal_analysis': seasonal_analysis,
            'intelligence_level': 'Advanced'
        }
        
        print(f"  🎯 AI Assessment: Advanced contextual understanding")
        print(f"  📊 Score: {context_score:.1f}/{self.weights['contextual_intelligence']}\n")
        
        return context_score
    
    def _analyze_fraud_patterns(self, data, issues, ai_insights):
        """Layer 6: AI Fraud Detection Intelligence"""
        print("🔍 Layer 6: AI Fraud Detection")
        
        # Get text from either 'reason' or 'letter_body' field
        letter_body = str(data.get('reason', data.get('letter_body', ''))).lower().strip()
        fraud_score = self.weights['fraud_detection']
        risk_level = "Low"
        detected_patterns = []
        
        # High-risk pattern detection
        for pattern in self.fraud_indicators['high_risk']:
            if re.search(pattern, letter_body, re.IGNORECASE):
                detected_patterns.append(f"High-risk pattern: {pattern}")
                fraud_score -= 8
                risk_level = "High"
                print(f"  🚨 High-risk pattern detected")
        
        # Medium-risk pattern detection
        for pattern in self.fraud_indicators['medium_risk']:
            if re.search(pattern, letter_body, re.IGNORECASE):
                detected_patterns.append(f"Medium-risk pattern: {pattern}")
                fraud_score -= 4
                if risk_level == "Low":
                    risk_level = "Medium"
                print(f"  ⚠️  Medium-risk pattern detected")
        
        # Suspicious language patterns - REMOVED (too strict)
        # Don't penalize for special characters or short text in reason field
        
        # Data consistency fraud checks - REMOVED (not applicable for reason field)
        # Name doesn't need to be in reason field
        
        # Length-based fraud detection - More lenient
        if len(letter_body) < 10:
            detected_patterns.append("Extremely short request")
            fraud_score -= 5
            risk_level = "Medium"
            print(f"  ⚠️  Suspiciously short request")
        # Removed max length check - long reasons are fine
        
        # Ensure minimum score
        fraud_score = max(0, fraud_score)
        
        # Risk assessment
        if risk_level == "High":
            issues['critical'].append("High fraud risk detected - manual verification required")
        elif risk_level == "Medium":
            issues['warning'].append("Medium fraud risk - additional verification recommended")
        
        ai_insights['fraud_analysis'] = {
            'risk_level': risk_level,
            'detected_patterns': detected_patterns,
            'fraud_score': fraud_score,
            'security_assessment': f"{risk_level} risk with {len(detected_patterns)} patterns detected"
        }
        
        if risk_level == "Low":
            print(f"  ✅ Low fraud risk detected")
        
        print(f"  🎯 AI Assessment: {risk_level} fraud risk")
        print(f"  📊 Score: {fraud_score:.1f}/{self.weights['fraud_detection']}\n")
        
        return fraud_score
    # ========================================
    # AI INTELLIGENCE METHODS
    # ========================================
    
    def _detect_purpose_ai(self, letter_body):
        """AI Purpose Detection with confidence scoring"""
        purpose_scores = {}
        
        for purpose, config in self.purpose_patterns.items():
            score = 0
            for keyword in config['keywords']:
                if keyword in letter_body:
                    score += 1
            
            if score > 0:
                # Boost score based on keyword density
                keyword_density = score / len(config['keywords'])
                purpose_scores[purpose] = score * keyword_density
        
        if purpose_scores:
            best_purpose = max(purpose_scores, key=purpose_scores.get)
            max_score = purpose_scores[best_purpose]
            confidence = min(1.0, max_score / 3)  # Normalize confidence
            
            return {
                'purpose': best_purpose,
                'confidence': confidence,
                'all_scores': purpose_scores
            }
        
        return {
            'purpose': 'general',
            'confidence': 0.3,
            'all_scores': {}
        }
    
    def _detect_urgency_ai(self, letter_body):
        """AI Urgency Detection with scoring"""
        urgency_score = 5  # Default medium urgency
        detected_level = 'medium'
        
        for level, keywords in self.urgency_indicators.items():
            for keyword in keywords:
                if keyword in letter_body:
                    if level == 'critical':
                        urgency_score = 10
                        detected_level = 'critical'
                    elif level == 'high' and urgency_score < 8:
                        urgency_score = 8
                        detected_level = 'high'
                    elif level == 'medium' and urgency_score < 6:
                        urgency_score = 6
                        detected_level = 'medium'
                    elif level == 'low':
                        urgency_score = 3
                        detected_level = 'low'
        
        return {
            'level': detected_level,
            'score': urgency_score,
            'keywords_found': [kw for level_kws in self.urgency_indicators.values() for kw in level_kws if kw in letter_body]
        }
    
    def _analyze_language_quality_ai(self, letter_body):
        """AI Language Quality Analysis"""
        if not letter_body or len(letter_body) < 5:
            return {'quality': 'poor', 'score': 1}
        
        quality_score = 5  # Start with medium
        
        # Length appropriateness
        if 20 <= len(letter_body) <= 300:
            quality_score += 1
        elif len(letter_body) < 10:
            quality_score -= 3
        
        # Sentence structure
        if '.' in letter_body:
            quality_score += 1
        
        # Capitalization
        if any(c.isupper() for c in letter_body):
            quality_score += 1
        
        # Word variety (not too repetitive)
        words = letter_body.split()
        if len(set(words)) / max(len(words), 1) > 0.7:
            quality_score += 1
        
        # Professional language indicators
        professional_words = ['request', 'certificate', 'purpose', 'kindly', 'please', 'thank', 'regards']
        if any(word in letter_body for word in professional_words):
            quality_score += 1
        
        # Excessive repetition penalty
        if re.search(r'(.)\1{4,}', letter_body):  # Same character repeated 5+ times
            quality_score -= 2
        
        quality_score = max(1, min(10, quality_score))
        
        if quality_score >= 8:
            quality_level = 'excellent'
        elif quality_score >= 6:
            quality_level = 'good'
        elif quality_score >= 4:
            quality_level = 'fair'
        else:
            quality_level = 'poor'
        
        return {
            'quality': quality_level,
            'score': quality_score
        }
    
    def _analyze_contextual_consistency_ai(self, data, detected_purpose):
        """AI Contextual Consistency Analysis"""
        inconsistencies = []
        
        # Department-Purpose consistency
        department = str(data.get('department', '')).lower()
        if detected_purpose in self.historical_patterns['department_purpose_correlation']:
            expected_purposes = self.historical_patterns['department_purpose_correlation'].get(department, [])
            if detected_purpose not in expected_purposes and detected_purpose != 'general':
                inconsistencies.append(f"Unusual purpose {detected_purpose} for {department} department")
        
        # Student year vs purpose consistency
        if data.get('batch'):
            try:
                batch_year = int(str(data.get('batch'))[:4])
                current_year = datetime.now().year
                student_year = current_year - batch_year + 1
                
                if detected_purpose == 'scholarship' and student_year > 4:
                    inconsistencies.append("Scholarship request from graduated student")
                elif detected_purpose == 'internship' and student_year > 3:
                    inconsistencies.append("Internship request from final year/graduated student")
            except:
                pass
        
        # Email domain consistency
        email = data.get('email', '')
        if email and '@' in email:
            domain = email.split('@')[1].lower()
            if detected_purpose == 'visa_immigration' and domain in ['gmail.com', 'yahoo.com']:
                # Personal emails for visa are normal
                pass
            elif detected_purpose == 'employment' and domain.endswith('.edu'):
                inconsistencies.append("Using academic email for employment purpose")
        
        consistency_level = 'consistent' if len(inconsistencies) == 0 else 'inconsistent'
        
        return {
            'level': consistency_level,
            'inconsistencies': inconsistencies
        }
    
    def _analyze_seasonal_patterns_ai(self, detected_purpose):
        """AI Seasonal Pattern Analysis"""
        current_month = datetime.now().month
        
        seasonal_relevance = 'normal'
        
        if detected_purpose in self.historical_patterns['seasonal_patterns']:
            purpose_key = detected_purpose.replace('_immigration', '').replace('_studies', '')
            
            if purpose_key == 'visa' and current_month in self.historical_patterns['seasonal_patterns']['visa_peak_months']:
                seasonal_relevance = 'peak_season'
            elif purpose_key == 'scholarship' and current_month in self.historical_patterns['seasonal_patterns']['scholarship_months']:
                seasonal_relevance = 'peak_season'
            elif purpose_key == 'employment' and current_month in self.historical_patterns['seasonal_patterns']['job_months']:
                seasonal_relevance = 'peak_season'
        
        return {
            'relevance': seasonal_relevance,
            'current_month': current_month
        }
    
    def _make_intelligent_decision(self, total_score, issues, ai_insights, request_data):
        """AI-Enhanced Decision Engine"""
        critical_issues = len(issues['critical'])
        warning_issues = len(issues['warning'])
        
        # Extract AI insights
        context_intel = ai_insights.get('contextual_intelligence', {})
        fraud_analysis = ai_insights.get('fraud_analysis', {})
        consistency_analysis = ai_insights.get('consistency_analysis', {})
        
        purpose_analysis = context_intel.get('purpose_analysis', {})
        urgency_analysis = context_intel.get('urgency_analysis', {})
        language_analysis = context_intel.get('language_analysis', {})
        consistency_check = context_intel.get('consistency_analysis', {})
        
        detected_purpose = purpose_analysis.get('purpose', 'general')
        urgency_level = urgency_analysis.get('level', 'medium')
        language_quality = language_analysis.get('quality', 'good')
        fraud_risk = fraud_analysis.get('risk_level', 'Low')
        context_consistency = consistency_check.get('level', 'consistent')
        data_consistency_level = consistency_analysis.get('consistency_level', 'High')
        
        # CRITICAL CANCELLATION CONDITIONS
        if critical_issues > 0:
            reason_parts = []
            for issue in issues['critical']:
                reason_parts.append(f"• {issue}")
            
            return {
                'status': 'cancelled',
                'destination': 'CANCELLED',
                'reason': f'🚨 Request cancelled due to {critical_issues} critical issue(s):\n' + '\n'.join(reason_parts),
                'confidence': 95
            }
        
        # HIGH FRAUD RISK CANCELLATION
        if fraud_risk == 'High':
            return {
                'status': 'cancelled',
                'destination': 'CANCELLED',
                'reason': f'🚨 Request cancelled due to high fraud risk. Security patterns detected require manual investigation.',
                'confidence': 90
            }
        
        # AI-ENHANCED ROUTING LOGIC
        
        # Dynamic threshold adjustment based on context
        dynamic_threshold = self.base_threshold
        
        # Adjust threshold based on urgency and legitimacy
        if urgency_level == 'critical' and detected_purpose in ['visa_immigration', 'employment']:
            dynamic_threshold -= 5  # Lower threshold for urgent legitimate requests
        elif fraud_risk == 'Medium':
            dynamic_threshold += 5  # Higher threshold for medium fraud risk
        
        # Confidence calculation
        confidence = 85
        if purpose_analysis.get('confidence', 0) >= 0.8:
            confidence += 5
        if fraud_risk == 'Low':
            confidence += 5
        if warning_issues == 0:
            confidence += 5
        
        # QUALITY CHECKS - Removed to allow threshold-based routing
        # Quality issues are already reflected in the score
        quality_issues = []
        
        # INTELLIGENT ROUTING DECISIONS
        
        if total_score >= dynamic_threshold:
            # HIGH PRIORITY FAST-TRACK
            if (urgency_level == 'critical' and 
                detected_purpose in ['visa_immigration', 'employment'] and 
                fraud_risk == 'Low'):
                
                return {
                    'status': 'auto_approved',
                    'destination': 'HOD',
                    'reason': f'🚀 FAST-TRACK: Score {total_score:.1f}/100 - Critical urgency {detected_purpose} request with excellent security profile. AI-prioritized for immediate HOD approval.',
                    'confidence': confidence
                }
            
            # STANDARD AUTO-APPROVAL
            else:
                context_info = f"Purpose: {detected_purpose}, Urgency: {urgency_level}, Security: {fraud_risk} risk"
                return {
                    'status': 'auto_approved',
                    'destination': 'HOD',
                    'reason': f'✅ AUTO-APPROVED: Score {total_score:.1f}/100 - AI analysis complete. {context_info}. All validations passed.',
                    'confidence': confidence
                }
        
        else:
            # INTELLIGENT MANAGER ROUTING
            context_details = []
            context_details.append(f"Purpose: {detected_purpose}")
            context_details.append(f"Urgency: {urgency_level}")
            context_details.append(f"Security Risk: {fraud_risk}")
            context_details.append(f"Warnings: {warning_issues}")
            
            routing_reason = f"Score {total_score:.1f}/100 (threshold: {dynamic_threshold})"
            
            if fraud_risk == 'Medium':
                routing_reason += " - Medium fraud risk requires human verification"
            elif warning_issues > 3:
                routing_reason += " - Multiple data inconsistencies need review"
            elif purpose_analysis.get('confidence', 0) < 0.5:
                routing_reason += " - Unclear request purpose needs clarification"
            
            return {
                'status': 'transferred',
                'destination': 'MANAGER',
                'reason': f'📋 MANAGER REVIEW: {routing_reason}. Context: {", ".join(context_details)}. AI recommends human verification.',
                'confidence': confidence - 10
            }
    
    def _display_ai_results(self, response, request_data):
        """Display comprehensive AI analysis results"""
        print(f"{'='*70}")
        print(f"🤖 AI AGENT ANALYSIS COMPLETE")
        print(f"{'='*70}")
        
        ai_insights = response.get('ai_insights', {})
        
        print(f"📊 OVERALL SCORE: {response['score']:.1f}/100")
        print(f"🎯 DECISION: {response['destination']}")
        print(f"📈 CONFIDENCE: {response['confidence']}%")
        print(f"🧠 INTELLIGENCE: {response['intelligence_level']}")
        
        print(f"\n🔍 AI LAYER ANALYSIS:")
        for layer, score in response.get('layer_scores', {}).items():
            print(f"  {layer.replace('_', ' ').title()}: {score:.1f}")
        
        # Context Intelligence Summary
        context_intel = ai_insights.get('contextual_intelligence', {})
        if context_intel:
            purpose = context_intel.get('purpose_analysis', {}).get('purpose', 'Unknown')
            urgency = context_intel.get('urgency_analysis', {}).get('level', 'Unknown')
            print(f"\n🎯 CONTEXT UNDERSTANDING:")
            print(f"  Purpose: {purpose}")
            print(f"  Urgency: {urgency}")
        
        # Fraud Analysis Summary
        fraud_analysis = ai_insights.get('fraud_analysis', {})
        if fraud_analysis:
            risk_level = fraud_analysis.get('risk_level', 'Unknown')
            print(f"  Security Risk: {risk_level}")
        
        print(f"\n💡 AI REASONING:")
        print(f"  {response['reason']}")
        
        print(f"\n{'='*70}\n")
    
    # Legacy method compatibility
    def save_validation_result(self, request_id, validation_result):
        """Save AI validation result to database"""
        try:
            # Extract AI insights for storage
            ai_insights = validation_result.get('ai_insights', {})
            layer_scores = validation_result.get('layer_scores', {})
            
            query_db(
                """INSERT INTO agent_decisions 
                   (request_id, decision_type, decision_reason, detailed_reason, routing_explanation, score, issues_found) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (
                    request_id,
                    'send_to_hod' if validation_result['destination'] == 'HOD' else 
                    'send_to_manager' if validation_result['destination'] == 'MANAGER' else
                    'cancel',
                    validation_result['reason'],
                    json.dumps(ai_insights),
                    json.dumps({
                        'ai_insights': ai_insights,
                        'layer_scores': layer_scores,
                        'confidence': validation_result.get('confidence', 85)
                    }),
                    validation_result['score'],
                    json.dumps(validation_result['issues'])
                ),
                commit=True
            )
            
            # Update request status
            status_map = {
                'HOD': 'PENDING_HOD',
                'MANAGER': 'PENDING_MANAGER',
                'CANCELLED': 'CANCELLED'
            }
            status = status_map.get(validation_result['destination'], 'PENDING_MANAGER')
            
            query_db(
                """UPDATE requests 
                   SET agent_score=%s, routed_by='AI_AGENT', routed_at=NOW(), status=%s, 
                       agent_routing_explanation=%s
                   WHERE request_id=%s""",
                (
                    validation_result['score'],
                    status,
                    json.dumps(ai_insights),
                    request_id
                ),
                commit=True
            )
            
            return True
        except Exception as e:
            print(f"❌ Error saving AI validation result: {str(e)}")
            return False