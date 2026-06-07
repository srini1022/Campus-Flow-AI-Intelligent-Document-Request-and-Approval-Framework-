"""
HODRejectionHandler - HOD Rejection Message Management
Handles HOD rejection messages when returning requests to Manager
"""

from database import query_db


class HODRejectionHandler:
    """Handler for HOD rejection messages"""
    
    @staticmethod
    def reject_to_manager(request_id, rejection_reason):
        """
        Update request status and save HOD rejection reason
        
        Args:
            request_id (int): Request ID
            rejection_reason (str): Reason for rejection
            
        Returns:
            bool: Success status
        """
        # Validate rejection reason
        if not rejection_reason or not rejection_reason.strip():
            return False
        
        try:
            # Update request status and save rejection reason
            query_db(
                """UPDATE requests 
                   SET status='PENDING_MANAGER', hod_rejection_reason=%s 
                   WHERE request_id=%s""",
                (rejection_reason.strip(), request_id),
                commit=True
            )
            
            return True
        except Exception as e:
            print(f"Error rejecting request to manager: {str(e)}")
            return False
    
    @staticmethod
    def get_rejection_reason(request_id):
        """
        Retrieve HOD rejection reason for display
        
        Args:
            request_id (int): Request ID
            
        Returns:
            str: Rejection reason or None
        """
        try:
            request = query_db(
                "SELECT hod_rejection_reason FROM requests WHERE request_id=%s",
                (request_id,),
                fetchone=True
            )
            
            if request:
                return request.get('hod_rejection_reason')
            
            return None
        except Exception as e:
            print(f"Error retrieving rejection reason: {str(e)}")
            return None
    
    @staticmethod
    def has_rejection_reason(request_id):
        """
        Check if request has a HOD rejection reason
        
        Args:
            request_id (int): Request ID
            
        Returns:
            bool: True if rejection reason exists
        """
        reason = HODRejectionHandler.get_rejection_reason(request_id)
        return reason is not None and len(reason.strip()) > 0
