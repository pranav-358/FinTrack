-- Create Database
CREATE DATABASE IF NOT EXISTS FinTrack;
USE FinTrack;

-- Departments Table
CREATE TABLE Departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    total_budget DECIMAL(15,2) NOT NULL,
    remaining_budget DECIMAL(15,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employees Table
CREATE TABLE Employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    department_id INT,
    role ENUM('admin', 'manager', 'employee') NOT NULL DEFAULT 'employee',
    base_salary DECIMAL(12,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE SET NULL
);

-- Expenses Table
CREATE TABLE Expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    department_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    approval_date TIMESTAMP NULL,
    approved_by INT NULL,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES Employees(employee_id) ON DELETE SET NULL
);

-- Payroll_Audit Table
CREATE TABLE Payroll_Audit (
    payroll_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    gross_salary DECIMAL(12,2) NOT NULL,
    tax_amount DECIMAL(10,2) NOT NULL,
    net_salary DECIMAL(12,2) NOT NULL,
    pay_period DATE NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE
);

-- Trigger for automatic budget deduction
DELIMITER //
CREATE TRIGGER after_expense_approval
AFTER UPDATE ON Expenses
FOR EACH ROW
BEGIN
    IF NEW.status = 'Approved' AND OLD.status != 'Approved' THEN
        UPDATE Departments 
        SET remaining_budget = remaining_budget - NEW.amount
        WHERE department_id = NEW.department_id;
    END IF;
END//
DELIMITER ;

-- Stored Procedure for payroll calculation
DELIMITER //
CREATE PROCEDURE GenerateMonthlyPayroll(IN pay_period DATE)
BEGIN
    INSERT INTO Payroll_Audit (employee_id, gross_salary, tax_amount, net_salary, pay_period)
    SELECT 
        employee_id,
        base_salary,
        CASE 
            WHEN base_salary > 60000 THEN base_salary * 0.12
            ELSE 0 
        END as tax_amount,
        CASE 
            WHEN base_salary > 60000 THEN base_salary * 0.88
            ELSE base_salary 
        END as net_salary,
        pay_period
    FROM Employees;
END//
DELIMITER ;

-- Grand Ledger View
CREATE VIEW Grand_Ledger AS
SELECT 
    e.expense_id,
    emp.first_name,
    emp.last_name,
    d.department_name,
    e.amount,
    e.description,
    e.status,
    e.submission_date,
    e.approval_date,
    approver.first_name as approved_by_first,
    approver.last_name as approved_by_last,
    'Expense' as transaction_type
FROM Expenses e
JOIN Employees emp ON e.employee_id = emp.employee_id
JOIN Departments d ON e.department_id = d.department_id
LEFT JOIN Employees approver ON e.approved_by = approver.employee_id

UNION ALL

SELECT 
    p.payroll_id,
    emp.first_name,
    emp.last_name,
    d.department_name,
    p.net_salary as amount,
    CONCAT('Payroll - ', p.pay_period) as description,
    'Processed' as status,
    p.processed_at as submission_date,
    p.processed_at as approval_date,
    'System' as approved_by_first,
    '' as approved_by_last,
    'Payroll' as transaction_type
FROM Payroll_Audit p
JOIN Employees emp ON p.employee_id = emp.employee_id
LEFT JOIN Departments d ON emp.department_id = d.department_id;
