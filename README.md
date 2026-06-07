# 🎓 Student Certificate Management System

A comprehensive web application for managing student certificate requests with AI-powered validation and digital certificate generation.

## 🚀 Features

### 🤖 AI-Powered Validation
- **4-Layer Validation System**: Completeness, Database Matching, Consistency, and Format Validation
- **Intelligent Routing**: Automatically routes requests to HOD (score ≥90) or Manager (score <90)
- **Detailed Explanations**: Provides comprehensive reasoning for all routing decisions
- **Security**: Cancels requests with critical issues (missing fields, invalid USN, etc.)

### 👥 Multi-Role System
- **Students**: Submit requests, track status, download certificates
- **Managers**: Review flagged requests, forward to HOD or reject with reasons
- **HODs**: Approve requests, generate certificates, or reject/return with reasons
- **Admins**: Manage users and system configuration

### 📜 Digital Certificate Generation
- **Professional PDF Certificates**: High-quality certificates with proper formatting
- **Digital Signatures**: HOD signatures in elegant Great Vibes font
- **QR Code Verification**: Each certificate includes a scannable QR code
- **Secure Download**: Students can download approved certificates

### 🔒 Security & Validation
- **Mandatory Rejection Reasons**: All rejections require detailed explanations
- **Form Validation**: Frontend and backend validation for all inputs
- **Data Integrity**: Comprehensive validation of all submitted data
- **Audit Trail**: Complete tracking of all actions and decisions

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript
- **PDF Generation**: ReportLab
- **QR Codes**: qrcode library
- **Authentication**: Session-based with role management

## 📋 Prerequisites

- Python 3.8+
- MySQL 5.7+
- Virtual Environment (recommended)

## 🚀 Quick Start

### 1. Environment Setup
```bash
# Activate virtual environment
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Configuration
```bash
# Create database
mysql -u root -p
CREATE DATABASE aifinal;

# Run migrations
mysql -u root -p aifinal < COMPLETE_DATABASE_SCHEMA.sql
```

### 3. Environment Variables
Copy `.env.example` to `.env` and configure:
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_secret_key_here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=aifinal
```

### 4. Start the Application
```bash
python app.py
```

The application will be available at `http://127.0.0.1:5001`

## 👤 Default Admin Credentials

- **Email**: `admin@college.edu`
- **Password**: `Admin@123`

⚠️ **Important**: Change the default admin password after first login!

### 📝 Note on Admin Credentials
The admin password was updated from `admin123` to `Admin@123` for enhanced security:
- **Why Changed**: The original password `admin123` was too weak and didn't meet security best practices
- **When Changed**: Updated in the database schema (`COMPLETE_DATABASE_SCHEMA.sql`) to use a stronger password with:
  - Capital letter (A)
  - Special character (@)
  - Numbers (123)
- **How It Works**: The password is stored as a bcrypt hash in the database for security
- **Location**: The password hash is defined in `COMPLETE_DATABASE_SCHEMA.sql` line 217-218

If you're unable to login, ensure you're using `Admin@123` (case-sensitive) and not the old `admin123` password.

## 📁 Project Structure

```
├── agents/                 # AI validation agents
│   ├── validation_agent.py
│   └── enhanced_validation_agent.py
├── services/              # Business logic services
├── templates/             # HTML templates
├── static/               # CSS, JS, images
├── utils/                # Utility functions
│   ├── bonafide_pdf_generator.py
│   └── qr_generator.py
├── migrations/           # Database migrations
├── outputs/              # Generated files
│   ├── pdfs/            # Certificate PDFs
│   ├── qr/              # QR code images
│   └── signatures/      # Signature files
├── app.py               # Main application
├── routes.py            # URL routes
├── database.py          # Database connection
└── config.py            # Configuration
```

## 🔄 Request Flow

1. **Student Submission**: Student fills out certificate request form
2. **AI Validation**: 4-layer validation system analyzes the request
3. **Intelligent Routing**:
   - Score ≥90: Auto-approved to HOD
   - Score <90: Sent to Manager for review
   - Critical issues: Request cancelled
4. **Manager Review** (if applicable): Manager can forward to HOD or reject
5. **HOD Decision**: HOD can approve, reject, or return to Manager
6. **Certificate Generation**: Approved requests generate PDF certificates
7. **Student Download**: Students can download their certificates

## 🎯 Validation Scoring

### Scoring Breakdown (Total: 100 points)
- **Completeness** (25 pts): All required fields filled
- **Database Match** (40 pts): Data matches student profile
- **Consistency** (20 pts): No data discrepancies
- **Valid Formats** (15 pts): Proper email, phone, USN formats

### Routing Logic
- **Score ≥ 90**: Direct to HOD (auto-approved)
- **Score < 90**: Route to Manager (manual review)
- **Critical Issues**: Cancel request (missing fields, invalid USN)

## 🔧 Configuration

### Database Schema
The system uses the following main tables:
- `users`: User accounts and authentication
- `students`: Student profiles and data
- `requests`: Certificate requests and status
- `agent_decisions`: AI validation results
- `certificates`: Generated certificate records

### File Uploads
- Certificate templates: `certificates/`
- Generated PDFs: `outputs/pdfs/`
- QR codes: `outputs/qr/`

## 🚨 Security Features

- **Input Validation**: All forms validated on frontend and backend
- **SQL Injection Protection**: Parameterized queries
- **Session Management**: Secure session handling
- **Role-Based Access**: Strict role-based permissions
- **Audit Logging**: All actions logged for accountability

## 📊 Monitoring & Logs

- **Request Status Tracking**: Complete status history
- **Agent Decision Logging**: All AI decisions recorded
- **User Action Audit**: All user actions tracked
- **Error Handling**: Comprehensive error logging

## 🔄 Backup & Recovery

### Database Backup
```bash
mysqldump -u root -p aifinal > backup_$(date +%Y%m%d).sql
```

### File Backup
Regularly backup the `outputs/` directory containing generated certificates.

## 🆘 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check MySQL service is running
   - Verify credentials in `.env` file
   - Ensure database exists

2. **Certificate Generation Fails**
   - Check `outputs/` directory permissions
   - Verify Great Vibes font is available
   - Check disk space

3. **QR Code Not Working**
   - Verify QR code images are generated
   - Check network connectivity for verification URLs

### Debug Mode
Set `FLASK_ENV=development` in `.env` for detailed error messages.

## 📞 Support

For technical support or questions:
- Check the troubleshooting section above
- Review application logs
- Verify database connectivity

## 🔒 Production Deployment

### Security Checklist
- [ ] Change default admin password
- [ ] Set `FLASK_ENV=production`
- [ ] Use strong `SECRET_KEY`
- [ ] Configure HTTPS
- [ ] Set up database backups
- [ ] Configure log rotation
- [ ] Restrict file permissions

### Performance Optimization
- Use a production WSGI server (Gunicorn, uWSGI)
- Configure database connection pooling
- Set up caching for static files
- Monitor system resources

## 📄 License

This project is proprietary software. All rights reserved.

---

**Version**: 1.0.0  
**Last Updated**: April 2026  
**Status**: Production Ready ✅