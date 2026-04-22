# ============================================
# FinTrack - Expense Management System
# Simplified Version for Easy Explanation
# ============================================

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import mysql.connector
from datetime import datetime
import os
from functools import wraps

# Initialize Flask application
app = Flask(__name__)
app.secret_key = os.urandom(24)


# DATABASE CONFIGURATION

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD_HERE',
    'database': 'FinTrack'
}

def get_db_connection():
    try:
        return mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database']
        )
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None

# Test database connection
def test_db_connection():
    try:
        conn = get_db_connection()
        if conn:
            print("✅ Database connection successful!")
            conn.close()
            return True
        else:
            print("❌ Database connection failed!")
            return False
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

# Authentication decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_role' not in session or session['user_role'] not in roles:
                return jsonify({'error': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')

@app.route('/login')
def login_page():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    email = data.get('email')
    password = data.get('password')
    department_id = data.get('department_id')
    base_salary = data.get('base_salary', 50000.00)
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        cursor = conn.cursor(dictionary=True)
        
        # Check if email already exists
        cursor.execute("SELECT * FROM Employees WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            return jsonify({'success': False, 'error': 'Email already registered'})
        
        # Check if department exists
        cursor.execute("SELECT * FROM Departments WHERE department_id = %s", (department_id,))
        department = cursor.fetchone()
        
        if not department:
            return jsonify({'success': False, 'error': 'Invalid department'})
        
        # Insert new employee (default role is 'employee')
        cursor.execute("""
            INSERT INTO Employees (first_name, last_name, email, password_hash, department_id, base_salary)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (first_name, last_name, email, password, department_id, base_salary))
        
        conn.commit()
        
        return jsonify({'success': True, 'message': 'Registration successful! Please login.'})
            
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        return jsonify({'success': False, 'error': str(e)})
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM Employees WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if user and user['password_hash'] == password:
            session['user_id'] = user['employee_id']
            session['user_role'] = user['role']
            session['department_id'] = user['department_id']
            session['user_name'] = f"{user['first_name']} {user['last_name']}"
            
            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        else:
            return jsonify({'success': False, 'error': 'Invalid credentials'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'redirect': url_for('index')})

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard_enhanced.html')

@app.route('/expenses')
@login_required
def expenses_page():
    return render_template('expenses.html')

@app.route('/payroll')
@login_required
def payroll_page():
    return render_template('payroll.html')

@app.route('/admin')
@login_required
@role_required(['admin'])
def admin_page():
    return render_template('admin.html')

@app.route('/api/user/role')
@login_required
def user_role():
    return jsonify({'role': session['user_role']})

@app.route('/api/dashboard/stats')
@login_required
def dashboard_stats():
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # Total budget
        if session['user_role'] == 'admin':
            cursor.execute("SELECT COALESCE(SUM(total_budget), 0) as total_budget FROM Departments")
        else:
            cursor.execute("SELECT COALESCE(total_budget, 0) as total_budget FROM Departments WHERE department_id = %s", (session['department_id'],))
        
        budget_result = cursor.fetchone()
        total_budget = budget_result['total_budget'] if budget_result and budget_result['total_budget'] else 0
        
        # Pending expenses
        if session['user_role'] in ['admin', 'manager']:
            cursor.execute("SELECT COUNT(*) as pending_expenses FROM Expenses WHERE status = 'Pending'")
        else:
            cursor.execute("SELECT COUNT(*) as pending_expenses FROM Expenses WHERE status = 'Pending' AND employee_id = %s", 
                          (session['user_id'],))
        pending_result = cursor.fetchone()
        pending_expenses = pending_result['pending_expenses'] if pending_result else 0
        
        # Approved this month
        month_start = datetime.now().replace(day=1)
        if session['user_role'] in ['admin', 'manager']:
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as approved_amount 
                FROM Expenses 
                WHERE status = 'Approved' AND approval_date >= %s
            """, (month_start,))
        else:
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as approved_amount 
                FROM Expenses 
                WHERE status = 'Approved' AND employee_id = %s AND approval_date >= %s
            """, (session['user_id'], month_start))
        approved_result = cursor.fetchone()
        approved_amount = approved_result['approved_amount'] if approved_result and approved_result['approved_amount'] else 0
        
        return jsonify({
            'total_budget': float(total_budget) if total_budget else 0.0,
            'pending_expenses': int(pending_expenses) if pending_expenses else 0,
            'approved_amount': float(approved_amount) if approved_amount else 0.0
        })
        
    except Exception as e:
        print(f"Dashboard stats error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/activity/recent')
@login_required
def recent_activity():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        if session['user_role'] in ['admin', 'manager']:
            cursor.execute("""
                SELECT 'expense' as type, amount, description, status, submission_date as date
                FROM Expenses 
                ORDER BY submission_date DESC 
                LIMIT 10
            """)
        else:
            cursor.execute("""
                SELECT 'expense' as type, amount, description, status, submission_date as date
                FROM Expenses 
                WHERE employee_id = %s
                ORDER BY submission_date DESC 
                LIMIT 10
            """, (session['user_id'],))
        
        activities = cursor.fetchall()
        return jsonify(activities)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/departments/stats')
@login_required
def departments_stats():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        if session['user_role'] == 'admin':
            cursor.execute("SELECT * FROM Departments ORDER BY department_name")
        else:
            cursor.execute("SELECT * FROM Departments WHERE department_id = %s", (session['department_id'],))
        
        departments = cursor.fetchall()
        return jsonify(departments)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/expenses', methods=['GET', 'POST'])
@login_required
def expenses():
    if request.method == 'GET':
        status_filter = request.args.get('status', '')
        date_from = request.args.get('date_from', '')
        date_to = request.args.get('date_to', '')
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            query = """
                SELECT e.*, emp.first_name, emp.last_name, d.department_name 
                FROM Expenses e
                JOIN Employees emp ON e.employee_id = emp.employee_id
                JOIN Departments d ON e.department_id = d.department_id
                WHERE 1=1
            """
            params = []
            
            if session['user_role'] != 'admin':
                query += " AND e.department_id = %s"
                params.append(session['department_id'])
            
            if status_filter:
                query += " AND e.status = %s"
                params.append(status_filter)
            
            if date_from:
                query += " AND DATE(e.submission_date) >= %s"
                params.append(date_from)
            
            if date_to:
                query += " AND DATE(e.submission_date) <= %s"
                params.append(date_to)
            
            query += " ORDER BY e.submission_date DESC"
            
            cursor.execute(query, params)
            expenses = cursor.fetchall()
            
            return jsonify(expenses)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
    
    elif request.method == 'POST':
        data = request.get_json()
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO Expenses (employee_id, department_id, amount, description)
                VALUES (%s, %s, %s, %s)
            """, (session['user_id'], session['department_id'], data['amount'], data['description']))
            
            conn.commit()
            return jsonify({'success': True})
            
        except Exception as e:
            if 'conn' in locals():
                conn.rollback()
            return jsonify({'error': str(e)}), 500
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()

@app.route('/api/expenses/<int:expense_id>/approve', methods=['POST'])
@login_required
@role_required(['admin', 'manager'])
def approve_expense(expense_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE Expenses 
            SET status = 'Approved', approval_date = NOW(), approved_by = %s
            WHERE expense_id = %s
        """, (session['user_id'], expense_id))
        
        conn.commit()
        return jsonify({'success': True})
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/payroll/history')
@login_required
def payroll_history():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        if session['user_role'] == 'admin':
            cursor.execute("""
                SELECT p.*, e.first_name, e.last_name 
                FROM Payroll_Audit p
                JOIN Employees e ON p.employee_id = e.employee_id
                ORDER BY p.pay_period DESC, e.last_name
            """)
        else:
            cursor.execute("""
                SELECT * FROM Payroll_Audit 
                WHERE employee_id = %s 
                ORDER BY pay_period DESC
            """, (session['user_id'],))
        
        payroll = cursor.fetchall()
        return jsonify(payroll)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/payroll/stats')
@login_required
def payroll_stats():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT base_salary FROM Employees WHERE employee_id = %s", (session['user_id'],))
        salary = cursor.fetchone()
        
        base_salary = salary['base_salary'] if salary else 0
        tax_rate = 12 if base_salary > 60000 else 0
        net_salary = base_salary * 0.88 if base_salary > 60000 else base_salary
        
        cursor.execute("""
            SELECT MAX(processed_at) as last_payment 
            FROM Payroll_Audit 
            WHERE employee_id = %s
        """, (session['user_id'],))
        
        last_payment = cursor.fetchone()['last_payment']
        
        return jsonify({
            'current_salary': float(base_salary),
            'tax_rate': tax_rate,
            'next_net_salary': float(net_salary),
            'last_payment': last_payment
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/payroll/generate', methods=['POST'])
@login_required
@role_required(['admin'])
def generate_payroll():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        pay_period = datetime.now().strftime('%Y-%m-%d')
        cursor.callproc('GenerateMonthlyPayroll', [pay_period])
        
        conn.commit()
        return jsonify({'success': True})
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/departments', methods=['GET', 'POST'])
@login_required
@role_required(['admin'])
def departments():
    if request.method == 'GET':
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT * FROM Departments ORDER BY department_name")
            departments = cursor.fetchall()
            
            return jsonify(departments)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
    
    elif request.method == 'POST':
        data = request.get_json()
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO Departments (department_name, total_budget, remaining_budget)
                VALUES (%s, %s, %s)
            """, (data['name'], data['budget'], data['budget']))
            
            conn.commit()
            return jsonify({'success': True})
            
        except Exception as e:
            if 'conn' in locals():
                conn.rollback()
            return jsonify({'error': str(e)}), 500
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()

@app.route('/api/admin/stats')
@login_required
@role_required(['admin'])
def admin_stats():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT COUNT(*) as total_employees FROM Employees")
        total_employees = cursor.fetchone()['total_employees']
        
        cursor.execute("SELECT COUNT(*) as total_departments FROM Departments")
        total_departments = cursor.fetchone()['total_departments']
        
        cursor.execute("SELECT COUNT(*) as total_expenses FROM Expenses")
        total_expenses = cursor.fetchone()['total_expenses']
        
        return jsonify({
            'total_employees': total_employees,
            'total_departments': total_departments,
            'total_expenses': total_expenses
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/audit')
@login_required
@role_required(['admin'])
def audit_trail():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        date_filter = request.args.get('date', '')
        
        if date_filter:
            cursor.execute("""
                SELECT * FROM Grand_Ledger 
                WHERE DATE(submission_date) = %s
                ORDER BY submission_date DESC
            """, (date_filter,))
        else:
            cursor.execute("SELECT * FROM Grand_Ledger ORDER BY submission_date DESC LIMIT 50")
        
        audit = cursor.fetchall()
        return jsonify(audit)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/departments/list')
def departments_list():
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT department_id, department_name FROM Departments ORDER BY department_name")
        departments = cursor.fetchall()
        
        return jsonify(departments)
        
    except Exception as e:
        print(f"Error loading departments: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/expenses/<int:expense_id>/reject', methods=['POST'])
@login_required
@role_required(['admin', 'manager'])
def reject_expense(expense_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE Expenses 
            SET status = 'Rejected', approval_date = NOW(), approved_by = %s
            WHERE expense_id = %s
        """, (session['user_id'], expense_id))
        
        conn.commit()
        return jsonify({'success': True})
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/employees')
@login_required
@role_required(['admin'])
def get_employees():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT e.*, d.department_name 
            FROM Employees e
            LEFT JOIN Departments d ON e.department_id = d.department_id
            ORDER BY e.last_name, e.first_name
        """)
        employees = cursor.fetchall()
        
        return jsonify(employees)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
@login_required
@role_required(['admin'])
def update_employee(employee_id):
    data = request.get_json()
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE Employees 
            SET first_name = %s, last_name = %s, email = %s, 
                department_id = %s, role = %s, base_salary = %s
            WHERE employee_id = %s
        """, (data['first_name'], data['last_name'], data['email'], 
              data['department_id'], data['role'], data['base_salary'], employee_id))
        
        conn.commit()
        return jsonify({'success': True})
        
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

@app.route('/api/budget/alerts')
@login_required
def budget_alerts():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get departments with low budget (less than 20% remaining)
        cursor.execute("""
            SELECT department_id, department_name, total_budget, remaining_budget,
                   ROUND((remaining_budget / total_budget) * 100, 2) as budget_percentage
            FROM Departments
            WHERE (remaining_budget / total_budget) < 0.20
            ORDER BY budget_percentage ASC
        """)
        alerts = cursor.fetchall()
        
        return jsonify(alerts)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == '__main__':
    # Test database connection before starting
    if test_db_connection():
        print("🚀 Starting FinTrack application...")
        app.run(debug=True, port=5000)
    else:
        print("💥 Cannot start application. Please check database configuration.")
