from reportlab.platypus import SimpleDocTemplate, Image, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import os


def create_certificate(pdf_path, student_data, request_data, signature_path, qr_path, certificate_id, timestamp, hod_name='HOD'):
    """
    Generate a single-page certificate PDF with student details, HOD signature, and QR code.
    OPTIMIZED: Ensures all content fits on ONE page with proper formatting.
    
    Args:
        pdf_path: Path to save the PDF
        student_data: Dictionary containing student details (name, usn, department, etc.)
        request_data: Dictionary containing request details (request_type, reason, etc.)
        signature_path: Path to HOD's signature image
        qr_path: Path to QR code image
        certificate_id: Unique certificate identifier
        timestamp: Date/time string
        hod_name: Name of the HOD signing the certificate (default: 'HOD')
    """
    # OPTIMIZED: Reduced margins for more space
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, 
                           rightMargin=40, leftMargin=40, 
                           topMargin=30, bottomMargin=30)
    
    styles = getSampleStyleSheet()
    
    # OPTIMIZED: Compact custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=20,  # Reduced from 24
        spaceAfter=8,  # Reduced from 20
        alignment=1,  # Center
        textColor=colors.darkblue,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Normal'],
        fontSize=11,  # Reduced from 14
        spaceAfter=4,  # Reduced from 10
        textColor=colors.darkblue,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,  # Reduced from 12
        spaceAfter=3,  # Reduced from 8
        fontName='Helvetica'
    )
    
    small_style = ParagraphStyle(
        'SmallStyle',
        parent=styles['Normal'],
        fontSize=8,
        spaceAfter=2,
        fontName='Helvetica'
    )
    
    elements = []
    
    # Title - COMPACT
    elements.append(Paragraph("OFFICIAL CERTIFICATE", title_style))
    elements.append(Paragraph(f"<font size=9>Certificate ID: {certificate_id}</font>", normal_style))
    elements.append(Spacer(1, 10))  # Reduced from 30
    
    # Student Details Section - COMPACT
    elements.append(Paragraph("<b>STUDENT DETAILS</b>", heading_style))
    elements.append(Spacer(1, 4))  # Reduced from 10
    
    student_details = [
        ["Name:", student_data.get('name', 'N/A')],
        ["USN:", student_data.get('usn', 'N/A')],
        ["Department:", student_data.get('department', 'N/A')],
        ["Semester:", str(student_data.get('semester', 'N/A'))],
        ["Email:", student_data.get('email', 'N/A')],
    ]
    
    # OPTIMIZED: Smaller table with reduced padding
    student_table = Table(student_details, colWidths=[1.5*inch, 4.5*inch])
    student_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),  # Reduced from 11
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),  # Reduced from 8
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(student_table)
    elements.append(Spacer(1, 10))  # Reduced from 25
    
    # Request Details Section - COMPACT
    elements.append(Paragraph("<b>REQUEST DETAILS</b>", heading_style))
    elements.append(Spacer(1, 4))  # Reduced from 10
    
    # OPTIMIZED: Truncate long reason text
    reason_text = request_data.get('reason', 'N/A')
    if len(reason_text) > 100:
        reason_text = reason_text[:97] + "..."
    
    request_details = [
        ["Request Type:", request_data.get('request_type', 'N/A')],
        ["Course:", request_data.get('course', 'N/A')],
        ["Batch:", request_data.get('batch', 'N/A')],
        ["Mobile:", request_data.get('mobile_number', 'N/A')],
        ["Reason:", reason_text],
    ]
    
    # OPTIMIZED: Smaller table
    request_table = Table(request_details, colWidths=[1.5*inch, 4.5*inch])
    request_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),  # Reduced from 11
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),  # Reduced from 8
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(request_table)
    elements.append(Spacer(1, 10))  # Reduced from 25
    
    # Approval Info - COMPACT
    elements.append(Paragraph("<b>APPROVAL INFORMATION</b>", heading_style))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"<font size=9>Date of Issue: {timestamp}</font>", small_style))
    elements.append(Paragraph("<font size=9 color='green'><b>Status: APPROVED</b></font>", small_style))
    elements.append(Spacer(1, 15))  # Reduced from 40
    
    # OPTIMIZED: Signature and QR in a table (side by side to save space)
    signature_qr_data = []
    signature_qr_row = []
    
    # HOD Signature column
    signature_elements = []
    signature_elements.append(Paragraph("<b>HOD Signature:</b>", small_style))
    if os.path.exists(signature_path):
        signature_img = Image(signature_path, width=120, height=50)  # Reduced size
        signature_elements.append(signature_img)
    signature_elements.append(Paragraph(f"<i>{hod_name}</i>", small_style))
    
    # QR Code column
    qr_elements = []
    qr_elements.append(Paragraph("<b>Scan to Verify:</b>", small_style))
    if os.path.exists(qr_path):
        qr_img = Image(qr_path, width=80, height=80)  # Reduced size
        qr_elements.append(qr_img)
    
    # Create side-by-side layout
    signature_qr_table = Table([[signature_elements, qr_elements]], colWidths=[3*inch, 3*inch])
    signature_qr_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
    ]))
    elements.append(signature_qr_table)
    
    # Footer - COMPACT
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        "<font size=7 color='gray'>This is a digitally signed certificate. Verify authenticity by scanning the QR code.</font>",
        small_style
    ))
    
    # Build PDF - SINGLE PAGE
    doc.build(elements)
    return pdf_path