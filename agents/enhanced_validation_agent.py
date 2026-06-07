"""
EnhancedValidationAgent - Extended ValidationAgent with Detailed Routing Explanations
Provides detailed, human-readable explanations for routing decisions to Manager, HOD, and Student
"""

import json
from agents.validation_agent import ValidationAgent
from database import query_db


class EnhancedValidationAgent(ValidationAgent):
    """Extended ValidationAgent with detailed routing explanations"""
    
    def validate_request(self, request_data):
        """
        Main validation pipeline with detailed routing explanation
        
        Returns:
            dict: {
                'score': int (0-100),
                'status': 'auto_approved' or 'transferred' or 'cancelled',
                'destination': 'HOD' or 'MANAGER' or 'CANCELLED',
                'reason': str,
                'detailed_reason': str,
                'routing_explanation': dict,  # NEW: Complete routing explanation
                'issues': list,
                'details': dict,
                'ai_insights': dict,
                'layer_scores': dict
            }
        """
        # Call parent validation
        response = super().validate_request(request_data)
        
        # Build detailed reason
        detailed_reason = self.build_detailed_reason(
            response['issues'],
            response['score'],
            response['destination']
        )
        
        response['detailed_reason'] = detailed_reason
        
        # Generate routing explanation for Manager/HOD/Student
        # Pass the entire response as details so it can access ai_insights and layer_scores
        routing_explanation = self.generate_routing_explanation(
            response['score'],
            response['destination'],
            response['issues'],
            response  # Pass entire response instead of just 'details'
        )
        
        response['routing_explanation'] = routing_explanation
        
        # Add 'details' key for backward compatibility if it doesn't exist
        if 'details' not in response:
            response['details'] = {
                'ai_insights': response.get('ai_insights', {}),
                'layer_scores': response.get('layer_scores', {})
            }
        
        return response
    
    def generate_routing_explanation(self, score, destination, issues, details):
        """Generate detailed explanation for routing decision"""
        
        explanation = {
            'title': '',
            'reason': '',
            'score_breakdown': {},
            'issues_summary': {},
            'recommendation': '',
            'confidence': 0
        }
        
        # Calculate confidence
        confidence = self.calculate_confidence(score, issues)
        explanation['confidence'] = confidence
        
        # Generate title and reason based on destination
        if destination == 'CANCELLED':
            explanation['title'] = "Request Cancelled"
            explanation['reason'] = self.generate_cancellation_reason(issues)
        
        elif destination == 'HOD':
            explanation['title'] = "Auto-Approved to HOD"
            explanation['reason'] = f"""This request was auto-approved by the agent and routed directly to you because the validation score is {score}/100, which meets the auto-approval threshold of 90/100.

All data has been verified and is complete. This request is ready for your approval. No further verification needed."""
        
        elif destination == 'MANAGER':
            explanation['title'] = "Routed to Manager for Review"
            explanation['reason'] = f"""This request was routed to you because the validation score is {score}/100, which is below the auto-approval threshold of 90/100.

Your review is needed to verify the data and make a final decision."""
        
        # Generate score breakdown - handle both response structures
        # ValidationAgent returns ai_insights and layer_scores at top level
        # Legacy code might have validation_details nested in details
        if 'ai_insights' in details:
            # New structure from ValidationAgent
            explanation['score_breakdown'] = self.generate_score_breakdown_from_insights(details.get('ai_insights', {}), details.get('layer_scores', {}))
        else:
            # Legacy structure or direct details
            explanation['score_breakdown'] = self.generate_score_breakdown(details)
        
        # Generate issues summary
        explanation['issues_summary'] = self.generate_issues_summary(issues)
        
        # Generate recommendation
        explanation['recommendation'] = self.generate_recommendation(
            score, 
            destination, 
            issues, 
            details
        )
        
        return explanation
    
    def calculate_confidence(self, score, issues):
        """Calculate confidence in routing decision"""
        
        if score >= 90:
            base = 50 + (score - 90) * 5  # 50-99
        else:
            base = 50 - (90 - score) * 5  # 10-50
        
        critical_penalty = len(issues['critical']) * 20
        warning_penalty = len(issues['warning']) * 5
        
        confidence = base - critical_penalty - warning_penalty
        return max(10, min(99, confidence))
    
    def generate_score_breakdown_from_insights(self, ai_insights, layer_scores):
        """Generate detailed score breakdown from AI insights (new ValidationAgent structure)"""
        
        breakdown = {}
        
        # Completeness
        c = ai_insights.get('completeness_analysis', {})
        breakdown['completeness'] = {
            'score': layer_scores.get('completeness', 0),
            'max': 18,
            'percentage': c.get('completeness_ratio', 0) * 100,
            'status': '✅' if c.get('quality_assessment', '') == 'Excellent' else '⚠️',
            'description': f"{c.get('filled_fields', 0)} out of {c.get('total_fields', 13)} fields filled"
        }
        
        # Database Match
        d = ai_insights.get('database_analysis', {})
        breakdown['database_match'] = {
            'score': layer_scores.get('database_match', 0),
            'max': 25,
            'percentage': d.get('match_ratio', 0) * 100,
            'status': '✅' if d.get('match_quality', '') == 'Excellent' else '⚠️',
            'description': f"{d.get('matching_fields', 0)} out of {d.get('total_fields', 5)} fields match database"
        }
        
        # Consistency
        cons = ai_insights.get('consistency_analysis', {})
        breakdown['consistency'] = {
            'score': layer_scores.get('consistency', 0),
            'max': 15,
            'percentage': 100 if cons.get('consistency_level', '') == 'High' else 50,
            'status': '✅' if cons.get('consistency_level', '') == 'High' else '⚠️',
            'description': f"{cons.get('inconsistencies_found', 0)} inconsistencies found"
        }
        
        # Format Validity
        f = ai_insights.get('format_analysis', {})
        breakdown['format_validity'] = {
            'score': layer_scores.get('format_validity', 0),
            'max': 12,
            'percentage': f.get('validity_ratio', 0) * 100,
            'status': '✅' if f.get('validity_quality', '') == 'Excellent' else '⚠️',
            'description': f"{f.get('valid_formats', 0)} out of {f.get('total_checks', 0)} formats valid"
        }
        
        # Contextual Intelligence
        ctx = ai_insights.get('contextual_analysis', {})
        breakdown['contextual_intelligence'] = {
            'score': layer_scores.get('contextual_intelligence', 0),
            'max': 20,
            'percentage': (layer_scores.get('contextual_intelligence', 0) / 20) * 100,
            'status': '✅' if ctx.get('language_quality', '') in ['Excellent', 'Good'] else '⚠️',
            'description': f"Purpose: {ctx.get('detected_purpose', 'Unknown')}, Urgency: {ctx.get('urgency_level', 'Unknown')}"
        }
        
        # Fraud Detection
        fraud = ai_insights.get('fraud_analysis', {})
        breakdown['fraud_detection'] = {
            'score': layer_scores.get('fraud_detection', 0),
            'max': 10,
            'percentage': (layer_scores.get('fraud_detection', 0) / 10) * 100,
            'status': '✅' if fraud.get('risk_level', '') == 'Low' else '⚠️',
            'description': f"Risk Level: {fraud.get('risk_level', 'Unknown')}"
        }
        
        return breakdown
    
    def generate_score_breakdown(self, details):
        """Generate detailed score breakdown (legacy structure support)"""
        
        breakdown = {}
        
        # Extract validation_details if nested
        validation_details = details.get('validation_details', details)
        
        # Completeness
        c = validation_details.get('completeness', {})
        breakdown['completeness'] = {
            'score': c.get('score', 0),
            'max': 25,
            'percentage': c.get('percentage', 0),
            'status': '✅' if c.get('score', 0) == 25 else '⚠️',
            'description': f"{c.get('filled_fields', 0)} out of {c.get('total_fields', 5)} fields filled"
        }
        
        # Matches
        m = validation_details.get('matches', {})
        breakdown['database_match'] = {
            'score': m.get('score', 0),
            'max': 40,
            'percentage': m.get('percentage', 0),
            'status': '✅' if m.get('score', 0) == 40 else '⚠️',
            'description': f"{m.get('matching_fields', 0)} out of {m.get('total_fields', 5)} fields match database"
        }
        
        # Consistency
        cons = validation_details.get('consistency', {})
        breakdown['consistency'] = {
            'score': cons.get('score', 0),
            'max': 20,
            'percentage': 100 if cons.get('score', 0) == 20 else (cons.get('score', 0) / 20) * 100,
            'status': '✅' if cons.get('score', 0) == 20 else '⚠️',
            'description': f"{cons.get('discrepancies', 0)} discrepancies found"
        }
        
        # Valid Data
        v = validation_details.get('valid_data', {})
        breakdown['valid_data'] = {
            'score': v.get('score', 0),
            'max': 15,
            'percentage': (v.get('valid_fields', 0) / 3) * 100 if v.get('valid_fields', 0) > 0 else 0,
            'status': '✅' if v.get('score', 0) == 15 else '⚠️',
            'description': f"{v.get('valid_fields', 0)} out of 3 formats valid"
        }
        
        return breakdown
    
    def generate_issues_summary(self, issues):
        """Generate summary of issues found"""
        
        summary = {
            'critical': [],
            'warnings': [],
            'info': []
        }
        
        for issue in issues['critical']:
            summary['critical'].append(issue)
        
        for issue in issues['warning']:
            summary['warnings'].append(issue)
        
        for issue in issues['info']:
            summary['info'].append(issue)
        
        return summary
    
    def generate_recommendation(self, score, destination, issues, details):
        """Generate recommendation based on routing"""
        
        if destination == 'CANCELLED':
            return "Please correct the issues and resubmit your request."
        
        elif destination == 'HOD':
            return "All data has been verified and is complete. Ready for approval."
        
        elif destination == 'MANAGER':
            recommendations = []
            
            # Check for specific issues
            if any('mismatch' in issue.lower() for issue in issues['warning']):
                recommendations.append("Verify mismatched fields with student")
            
            if any('invalid' in issue.lower() for issue in issues['warning']):
                recommendations.append("Check invalid data formats")
            
            if any('inconsistency' in issue.lower() for issue in issues['warning']):
                recommendations.append("Verify data consistency")
            
            if not recommendations:
                recommendations.append("Review all details before making a decision")
            
            return " | ".join(recommendations)
        
        return "Review and make a decision"
    
    def generate_cancellation_reason(self, issues):
        """Generate cancellation reason"""
        
        if not issues['critical']:
            return "Request cancelled due to validation errors"
        
        reasons = []
        for issue in issues['critical']:
            reasons.append(f"• {issue}")
        
        return "Request cancelled due to the following critical issues:\n" + "\n".join(reasons)
    
    def build_detailed_reason(self, issues, score, destination):
        """
        Build human-readable detailed reason from validation issues
        
        Args:
            issues (dict): Issues dict with 'critical', 'warning', 'info' keys
            score (int): Validation score 0-100
            destination (str): 'HOD' or 'MANAGER' or 'CANCELLED'
            
        Returns:
            str: Formatted detailed reason
        """
        reason_parts = []
        
        # Add score context
        reason_parts.append(f"Validation Score: {score}/100")
        
        # Add critical issues
        if issues.get('critical'):
            reason_parts.append("\nCritical Issues:")
            for issue in issues['critical']:
                reason_parts.append(f"  • {issue}")
        
        # Add warnings
        if issues.get('warning'):
            reason_parts.append("\nWarnings:")
            for issue in issues['warning']:
                reason_parts.append(f"  • {issue}")
        
        # Add recommendation
        if destination == 'MANAGER':
            reason_parts.append("\nRecommendation: Manual review required by Manager")
        elif destination == 'HOD':
            reason_parts.append("\nRecommendation: Auto-approved - All data verified and complete")
        elif destination == 'CANCELLED':
            reason_parts.append("\nRecommendation: Please correct the issues and resubmit")
        
        return '\n'.join(reason_parts)
    
    def save_validation_result(self, request_id, validation_result):
        """
        Save validation result with routing explanation
        
        Args:
            request_id (int): Request ID
            validation_result (dict): Validation result from validate_request()
            
        Returns:
            bool: Success status
        """
        try:
            # Extract details
            detailed_reason = validation_result.get('detailed_reason', '')
            routing_explanation = validation_result.get('routing_explanation', {})
            
            # Save to agent_decisions table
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
                    detailed_reason,
                    json.dumps(routing_explanation),
                    validation_result['score'],
                    json.dumps(validation_result['issues'])
                ),
                commit=True
            )
            
            # Determine status
            status_map = {
                'HOD': 'PENDING_HOD',
                'MANAGER': 'PENDING_MANAGER',
                'CANCELLED': 'CANCELLED'
            }
            status = status_map.get(validation_result['destination'], 'PENDING_MANAGER')
            
            # Update request with agent score and routing info
            query_db(
                """UPDATE requests 
                   SET agent_score=%s, routed_by='AGENT', routed_at=NOW(), status=%s, 
                       agent_routing_explanation=%s
                   WHERE request_id=%s""",
                (
                    validation_result['score'],
                    status,
                    json.dumps(routing_explanation),
                    request_id
                ),
                commit=True
            )
            
            return True
        except Exception as e:
            print(f"Error saving validation result: {str(e)}")
            return False
