# FinTrack - Enterprise Expense Management System 💰

A modern web application for managing business expenses, payroll, and department budgets.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)

## ✨ Features

- 💰 Real-time expense tracking and approval
- 📊 Interactive dashboard with Chart.js visualizations
- 💳 Automated payroll processing with tax calculations
- 🏢 Department budget management
- 🔒 Role-based access control (Admin, Manager, Employee)
- 📱 Fully responsive glassmorphism design
- 🎨 Modern UI with smooth animations

## 🚀 Tech Stack

- **Backend**: Python, Flask
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Charts**: Chart.js
- **Design**: Glassmorphism, Gradient themes

## 📦 Installation

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- pip (Python package manager)

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/fintrack.git
cd fintrack
```

### 2. Install Dependencies
```bash
pip install flask mysql-connector-python
```

### 3. Database Setup
```bash
# Login to MySQL
mysql -u root -p

# Run schema file
source schema.sql
```

### 4. Configure Database
**IMPORTANT**: Update database credentials in `app.py` (lines 13-18):
```python
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD_HERE',  # Change this!
    'database': 'FinTrack'
}
```

### 5. Run Application
```bash
python app.py
```

### 6. Access Application
Open browser: `http://127.0.0.1:5000`

## 👥 Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@fintrack.com | admin123 |
| **Manager** | s.manager@fintrack.com | manager123 |
| **Employee** | j.employee@fintrack.com | employee123 |

## 📁 Project Structure

```
FinTrack/
├── app.py                        # Main Flask application
├── app_simplified.py             # Simplified version for learning
├── schema.sql                    # Database schema & sample data
├── templates/                    # HTML templates
│   ├── base.html                 # Base template with navigation
│   ├── landing.html              # Landing page
│   ├── login.html                # Login page
│   ├── register.html             # Registration page
│   ├── dashboard_enhanced.html   # Dashboard with charts
│   ├── expenses.html             # Expense management
│   ├── payroll.html              # Payroll system
│   └── admin.html                # Admin panel
└── static/                       # Static files
    ├── css/
    │   ├── main.css              # Main styles (glassmorphism)
    │   ├── animations.css        # Animation styles
    │   ├── auth.css              # Auth page styles
    │   └── landing.css           # Landing page styles
    └── js/
        └── app.js                # JavaScript utilities
```

## 🎯 Key Features

### For Employees 👤
- ✅ Submit expense requests
- ✅ View expense status
- ✅ Check payroll information
- ✅ View personal dashboard

### For Managers 👔
- ✅ Approve/reject expenses
- ✅ View department budgets
- ✅ Monitor team expenses
- ✅ Access department reports

### For Admins 👨‍💼
- ✅ Full system access
- ✅ Manage departments
- ✅ Generate monthly payroll
- ✅ View complete audit trails
- ✅ Manage employees

## 🗄️ Database Schema

### Tables:
1. **Departments** - Department info and budgets
2. **Employees** - User accounts and profiles
3. **Expenses** - Expense tracking and approval
4. **Payroll_Audit** - Payroll history and records

### Features:
- **Trigger**: Auto-deduct budget when expense approved
- **Stored Procedure**: Generate monthly payroll
- **View**: Grand_Ledger for complete audit trail

## 🎨 UI Features

- Modern glassmorphism design
- Gradient color themes
- Smooth animations and transitions
- Interactive Chart.js visualizations
- Toast notifications
- Loading states
- Responsive design

## 🔒 Security Features

- Session-based authentication
- Role-based access control
- SQL injection prevention (parameterized queries)
- Password hashing (in production, use bcrypt)
- CSRF protection

## 📸 Screenshots

### Dashboard
![Dashboard with interactive charts and statistics]

### Expense Management
![Expense submission and approval workflow]

### Payroll System
![Automated payroll with tax calculations]

## 🛠️ Development

### Run in Debug Mode
```bash
python app.py
# Debug mode is enabled by default
```

### Database Reset
```bash
mysql -u root -p
DROP DATABASE FinTrack;
source schema.sql
```

## 📝 API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `POST /logout` - User logout

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/activity/recent` - Get recent activity

### Expenses
- `GET /api/expenses` - Get all expenses (with filters)
- `POST /api/expenses` - Submit new expense
- `POST /api/expenses/<id>/approve` - Approve expense
- `POST /api/expenses/<id>/reject` - Reject expense

### Payroll
- `GET /api/payroll/history` - Get payroll history
- `GET /api/payroll/stats` - Get payroll statistics
- `POST /api/payroll/generate` - Generate monthly payroll (admin)

### Admin
- `GET /api/departments` - Get all departments
- `POST /api/departments` - Create new department
- `GET /api/admin/stats` - Get system statistics
- `GET /api/audit` - Get audit trail

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - feel free to use this project for learning or commercial purposes.

## 👨‍💻 Author

**Pranav**
- Year: 2026
- Project: College Demo/Portfolio

## 🙏 Acknowledgments

- Flask documentation
- Chart.js for data visualization
- MySQL for database management
- Modern CSS techniques (glassmorphism)

## 📞 Support

For issues or questions, please open an issue on GitHub.

---

**⭐ If you find this project helpful, please give it a star!**
