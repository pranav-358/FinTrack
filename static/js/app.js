class FinTrackApp {
    constructor() {
        this.currentPage = 'dashboard';
        this.userRole = ''; // Store user role globally
        this.init();
    }

    async init() {
        await this.loadUserRole();
        this.setupEventListeners();
        await this.loadPage(this.currentPage);
    }

    async loadUserRole() {
        try {
            const response = await fetch('/api/user/role');
            const data = await response.json();
            this.userRole = data.role;
            window.userRole = data.role; // Make it globally available
        } catch (error) {
            console.error('Error loading user role:', error);
        }
    }

    setupEventListeners() {
        // Navigation - Use event delegation for dynamic content
        document.addEventListener('click', (e) => {
            if (e.target.matches('.sidebar-nav a')) {
                e.preventDefault();
                const page = e.target.getAttribute('href').substring(1);
                this.loadPage(page);
            }
        });

        // Form submissions - Use event delegation
        document.addEventListener('submit', (e) => {
            if (e.target.matches('#expense-form')) {
                e.preventDefault();
                this.submitExpense();
            }
            if (e.target.matches('#department-form')) {
                e.preventDefault();
                this.createDepartment();
            }
            if (e.target.matches('#login-form')) {
                e.preventDefault();
                this.handleLogin();
            }
        });
    }

    async loadPage(page) {
        this.currentPage = page;
        document.getElementById('page-title').textContent = this.capitalize(page);
        
        try {
            // Use Flask routes instead of direct template fetching
            const response = await fetch(`/${page}`);
            if (!response.ok) {
                throw new Error(`Failed to load ${page}`);
            }
            
            const html = await response.text();
            document.getElementById('content-area').innerHTML = html;
            
            // Load page-specific functionality
            await this.loadPageScripts(page);
            
        } catch (error) {
            console.error('Error loading page:', error);
            this.showErrorPage();
        }
    }

    async loadPageScripts(page) {
        switch(page) {
            case 'expenses':
                await this.loadExpenses();
                break;
            case 'payroll':
                await this.loadPayroll();
                break;
            case 'admin':
                await this.loadAdmin();
                break;
            case 'dashboard':
                await this.loadDashboard();
                break;
        }
    }

    showErrorPage() {
        document.getElementById('content-area').innerHTML = `
            <div class="error-container">
                <h2>Page Not Found</h2>
                <p>The requested page could not be loaded.</p>
                <button onclick="app.loadPage('dashboard')" class="btn btn-primary">
                    Return to Dashboard
                </button>
            </div>
        `;
    }

    async loadExpenses() {
        try {
            const response = await fetch('/api/expenses');
            if (!response.ok) throw new Error('Failed to load expenses');
            
            const expenses = await response.json();
            this.renderExpenses(expenses);
            
            // Setup expense form if it exists
            const expenseForm = document.getElementById('expense-form');
            if (expenseForm) {
                expenseForm.addEventListener('submit', (e) => {
                    e.preventDefault();
                    this.submitExpense();
                });
            }
            
        } catch (error) {
            console.error('Error loading expenses:', error);
            this.showNotification('Error loading expenses', 'error');
        }
    }

    renderExpenses(expenses) {
        const tbody = document.querySelector('#expenses-table tbody');
        if (!tbody) return;
        
        if (expenses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align: center;">No expenses found</td></tr>';
            return;
        }

        tbody.innerHTML = expenses.map(expense => `
            <tr class="fade-in">
                <td>${expense.expense_id}</td>
                <td>${expense.first_name} ${expense.last_name}</td>
                <td>${expense.department_name}</td>
                <td>$${parseFloat(expense.amount).toFixed(2)}</td>
                <td>${expense.description}</td>
                <td class="status-${expense.status.toLowerCase()}">${expense.status}</td>
                <td>${new Date(expense.submission_date).toLocaleDateString()}</td>
                <td>
                    ${expense.status === 'Pending' && (this.userRole === 'admin' || this.userRole === 'manager') ? 
                    `<button class="btn btn-primary" onclick="app.approveExpense(${expense.expense_id})">Approve</button>` : 
                    expense.approval_date ? new Date(expense.approval_date).toLocaleDateString() : '-'}
                </td>
            </tr>
        `).join('');
    }

    async submitExpense() {
        const form = document.getElementById('expense-form');
        if (!form) return;
        
        const formData = new FormData(form);
        const data = {
            amount: parseFloat(formData.get('amount')),
            description: formData.get('description')
        };

        try {
            const response = await fetch('/api/expenses', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (response.ok) {
                this.showNotification('Expense submitted successfully!', 'success');
                form.reset();
                await this.loadExpenses();
            } else {
                throw new Error('Failed to submit expense');
            }
        } catch (error) {
            this.showNotification('Error submitting expense', 'error');
        }
    }

    async approveExpense(expenseId) {
        try {
            const response = await fetch(`/api/expenses/${expenseId}/approve`, {
                method: 'POST'
            });

            if (response.ok) {
                this.showNotification('Expense approved!', 'success');
                await this.loadExpenses();
            } else {
                throw new Error('Failed to approve expense');
            }
        } catch (error) {
            this.showNotification('Error approving expense', 'error');
        }
    }

    async loadPayroll() {
        try {
            const response = await fetch('/api/payroll/history');
            if (!response.ok) throw new Error('Failed to load payroll');
            
            const payroll = await response.json();
            this.renderPayroll(payroll);
            
        } catch (error) {
            console.error('Error loading payroll:', error);
            this.showNotification('Error loading payroll', 'error');
        }
    }

    renderPayroll(payroll) {
        const tbody = document.querySelector('#payroll-table tbody');
        if (!tbody) return;
        
        if (payroll.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">No payroll records found</td></tr>';
            return;
        }

        tbody.innerHTML = payroll.map(record => `
            <tr class="fade-in">
                <td>${new Date(record.pay_period).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</td>
                <td>$${parseFloat(record.gross_salary).toLocaleString()}</td>
                <td>$${parseFloat(record.tax_amount).toLocaleString()}</td>
                <td><strong>$${parseFloat(record.net_salary).toLocaleString()}</strong></td>
                <td>${new Date(record.processed_at).toLocaleDateString()}</td>
            </tr>
        `).join('');
    }

    async loadAdmin() {
        try {
            await this.loadDepartments();
            await this.loadSystemStats();
            await this.loadAuditTrail();
            
            // Setup department form
            const departmentForm = document.getElementById('department-form');
            if (departmentForm) {
                departmentForm.addEventListener('submit', (e) => {
                    e.preventDefault();
                    this.createDepartment();
                });
            }
            
        } catch (error) {
            console.error('Error loading admin page:', error);
            this.showNotification('Error loading admin data', 'error');
        }
    }

    async loadDashboard() {
        try {
            await this.loadDashboardStats();
            await this.loadRecentActivity();
            await this.loadDepartmentStats();
            
        } catch (error) {
            console.error('Error loading dashboard:', error);
            this.showNotification('Error loading dashboard data', 'error');
        }
    }

    async handleLogin() {
        const form = document.getElementById('login-form');
        if (!form) return;
        
        const formData = new FormData(form);
        const data = {
            email: formData.get('email'),
            password: formData.get('password')
        };

        try {
            const response = await fetch('/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                window.location.href = result.redirect;
            } else {
                this.showNotification('Login failed: ' + result.error, 'error');
            }
        } catch (error) {
            this.showNotification('Login error: ' + error, 'error');
        }
    }

    showNotification(message, type) {
        // Remove existing notifications
        document.querySelectorAll('.notification').forEach(n => n.remove());
        
        const notification = document.createElement('div');
        notification.className = `notification notification-${type} slide-up`;
        notification.textContent = message;
        
        // Add close button
        const closeBtn = document.createElement('button');
        closeBtn.innerHTML = '&times;';
        closeBtn.style.cssText = 'margin-left: 1rem; background: none; border: none; color: white; cursor: pointer;';
        closeBtn.onclick = () => notification.remove();
        notification.appendChild(closeBtn);
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }

    capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    // Add these missing methods that are referenced in your HTML
    async createDepartment() {
        const form = document.getElementById('department-form');
        if (!form) return;
        
        const formData = new FormData(form);
        const data = {
            name: formData.get('name'),
            budget: parseFloat(formData.get('budget'))
        };

        try {
            const response = await fetch('/api/departments', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (response.ok) {
                this.showNotification('Department created successfully!', 'success');
                form.reset();
                await this.loadDepartments();
            } else {
                throw new Error('Failed to create department');
            }
        } catch (error) {
            this.showNotification('Error creating department', 'error');
        }
    }

    async loadDepartments() {
        try {
            const response = await fetch('/api/departments');
            const departments = await response.json();
            // Add your department rendering logic here
        } catch (error) {
            console.error('Error loading departments:', error);
        }
    }

    async loadSystemStats() {
        try {
            const response = await fetch('/api/admin/stats');
            const stats = await response.json();
            // Add your stats rendering logic here
        } catch (error) {
            console.error('Error loading system stats:', error);
        }
    }

    async loadAuditTrail() {
        try {
            const response = await fetch('/api/audit');
            const audit = await response.json();
            // Add your audit trail rendering logic here
        } catch (error) {
            console.error('Error loading audit trail:', error);
        }
    }

    async loadDashboardStats() {
        try {
            const response = await fetch('/api/dashboard/stats');
            const stats = await response.json();
            // Add your dashboard stats rendering logic here
        } catch (error) {
            console.error('Error loading dashboard stats:', error);
        }
    }

    async loadRecentActivity() {
        try {
            const response = await fetch('/api/activity/recent');
            const activities = await response.json();
            // Add your activity rendering logic here
        } catch (error) {
            console.error('Error loading recent activity:', error);
        }
    }

    async loadDepartmentStats() {
        try {
            const response = await fetch('/api/departments/stats');
            const departments = await response.json();
            // Add your department stats rendering logic here
        } catch (error) {
            console.error('Error loading department stats:', error);
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FinTrackApp();
});

// Logout function
async function logout() {
    try {
        const response = await fetch('/logout', { method: 'POST' });
        if (response.ok) {
            window.location.href = '/';
        } else {
            throw new Error('Logout failed');
        }
    } catch (error) {
        console.error('Logout error:', error);
        app.showNotification('Logout failed', 'error');
    }
}

// Ripple effect for buttons
document.addEventListener('click', (e) => {
    if (e.target.matches('.btn')) {
        const btn = e.target;
        const ripple = document.createElement('span');
        ripple.className = 'ripple';
        
        const diameter = Math.max(btn.clientWidth, btn.clientHeight);
        const radius = diameter / 2;
        
        ripple.style.width = ripple.style.height = `${diameter}px`;
        ripple.style.left = `${e.clientX - btn.offsetLeft - radius}px`;
        ripple.style.top = `${e.clientY - btn.offsetTop - radius}px`;
        
        btn.appendChild(ripple);
        
        setTimeout(() => {
            if (ripple.parentNode) {
                ripple.remove();
            }
        }, 600);
    }
});

// Make userRole globally available
let userRole = '';
