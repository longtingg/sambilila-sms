
# Sambilila School Management System

A comprehensive web-based school management system for Zambian secondary schools following the Competency-Based Curriculum (CBC).

## 🌐 Live Demo
**URL:** [https://encrypted.pythonanywhere.com](https://encrypted.pythonanywhere.com)

## 📋 Features

### 8 Integrated Modules
1. **Student Registration & Enrollment** - Auto-generated student IDs, guardian management
2. **Teacher & Staff Management** - Qualification tracking, specialization assignment
3. **Class & Subject Management** - CBC-aligned (STEM, Regular, Arts streams)
4. **Gradebook & Academic Records** - Encrypted scores, report cards
5. **Attendance Tracking** - Daily registers, per-subject tracking
6. **Communication & Announcements** - Role-targeted, priority levels
7. **Fee Management** - Payment tracking, balance monitoring
8. **Library Management** - Book catalog, borrowing/return system

### 🔐 5 Security Features
1. **Authentication & Authorization** - Custom user model, account lockout (5 attempts/15min)
2. **AES-256-CBC Encryption** - 11 sensitive fields encrypted at application layer
3. **Role-Based Access Control** - Admin/Teacher/Student roles with granular permissions
4. **Input Validation** - Zambian phone/NRC validation, SQL injection prevention, XSS protection
5. **Audit Logging** - Blockchain-style hash-chained audit trail

## 🏫 CBC Curriculum Structure
- **Grades:** 8, 9, 10, 11, 12
- **Streams:** STEM, Regular, Arts
- **Subjects:** 14 subjects aligned with Zambian curriculum

## 🛠️ Technology Stack

| Technology | Version |
|------------|---------|
| Python | 3.13 |
| Django | 5.0.1 |
| PyCryptodome | 3.20.0 |
| Bootstrap | 5.3 |
| Database | SQLite |
| Deployment | PythonAnywhere |

sambilila_core/
├── sambilila_core/          # Project configuration
├── accounts/                # User management
├── students/                # Student management
├── teachers/                # Teacher management
├── courses/                 # Class & Subject management
├── grades/                  # Academic records
├── attendance/              # Attendance tracking
├── announcements/           # Communication
├── fees/                    # Financial management
├── library/                 # Library management
├── templates/               # HTML templates
├── static/                  # CSS, JS files
└── manage.py               # Django management


🎨 UI Features

    Dark animated gradient background

    Glass-morphism card design

    Responsive layout (mobile-friendly)

    Quote carousel with Zambian leaders

    Role-specific dashboards

    Custom error pages (403, 404, 500)

🔒 Security Implementation
Encryption

    AES-256-CBC with per-record random IVs

    SHA-256 key derivation

    11 encrypted fields across 5 models

    Transparent property-based access

Audit Trail

    Blockchain-style hash chaining

    Immutable log entries

    IP tracking

    Complete CRUD event logging

👨‍💻 Developer

Name: Musonda Chawe
Student ID: 2************
College: Evelyn Hone College of Applied Arts and Commerce
Course: Computer Security
Lecturer: Miss Mulenga M
📄 License

This project is created for academic purposes and small scale Commercial use by Musonda Chawe.
📸 Screenshots
Login Page

https://screenshots/login.png
Admin Dashboard

https://screenshots/admin_dashboard.png
Student Dashboard

https://screenshots/student_dashboard.png

© 2026 Sambilila School Management System | Developed by Musonda Chawe
EOF
