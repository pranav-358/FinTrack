# FinTrack - Enterprise Expense Management System

A modern web application for managing business expenses, payroll, and department budgets.

## Features

- 💰 Real-time expense tracking and approval
- 📊 Interactive dashboard with analytics
- 💳 Automated payroll processing
- 🏢 Department budget management
- 🔒 Role-based access control (Admin, Manager, Employee)
- 📱 Fully responsive design

## Tech Stack

- **Backend**: Python, Flask
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)

## Quick Start

### 1. Database Setup
```bash
# Create database in MySQL
mysql -u root -p < schema.sql
```

### 2. Configure Database
Edit `app.py` (lines 13-18):
```python
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD',
    'database': 'FinTrack'
}
```

### 3. Run Application
```bash
python app.py
```

### 4. Access Application
```
http://127.0.0.1:5000
```

## Demo Accounts

**Admin:**
- Email: admin@fintrack.com
- Password: admin123

**Manager:**
- Email: s.manager@fintrack.com
- Password: manager123

**Employee:**
- Email: j.employee@fintrack.com
- Password: employee123

## Project Structure

```
FinTrack/
├── app.py              # Main Flask application
├── schema.sql          # Database schema
├── templates/          # HTML templates
│   ├── landing.html    # Landing page
│   ├── login.html      # Login page
│   ├── register.html   # Registration page
│   ├── dashboard.html  # Dashboard
│   ├── expenses.html   # Expense management
│   ├── payroll.html    # Payroll system
│   └── admin.html      # Admin panel
└── static/             # Static files
    ├── css/            # Stylesheets
    └── js/             # JavaScript files
```

## Key Features

### For Employees
- Submit expense requests
- View expense status
- Check payroll information
- View personal dashboard

### For Managers
- Approve/reject expenses
- View department budgets
- Monitor team expenses
- Access department reports

### For Admins
- Full system access
- Manage departments
- Generate payroll
- View audit trails
- Manage employees

## Database Schema

- **Departments**: Department information and budgets
- **Employees**: User accounts and profiles
- **Expenses**: Expense tracking and approval
- **Payroll_Audit**: Payroll history and records

## License

MIT License

## Author

Pranav - 2026
