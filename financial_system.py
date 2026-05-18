"""
Dual-Module Financial Management System: Payroll & Student Expense Tracking
MULTI-USER VERSION WITH ROLE-BASED ACCESS CONTROL

SETUP INSTRUCTIONS:
1. Install: pip install mysql-connector-python pandas matplotlib reportlab openpyxl
2. Run SQL commands in MySQL (see below)
3. Update DB_CONFIG password
4. Run this script
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import mysql.connector
from mysql.connector import Error
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import os

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Anamika22122005*',  # CHANGE THIS
    'database': 'financial_system'
}

"""
MYSQL SETUP - Run these commands:

CREATE DATABASE IF NOT EXISTS financial_system;
USE financial_system;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role ENUM('Admin', 'HR_Manager', 'Finance_Staff', 'Student') DEFAULT 'Finance_Staff',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample users for different roles
INSERT INTO users (username, password, full_name, role) VALUES 
('admin', 'admin123', 'System Administrator', 'Admin');
INSERT INTO users (username, password, full_name, role) VALUES ('hr_manager', 'hr123', 'HR Department Manager', 'HR_Manager');
INSERT INTO users (username, password, full_name, role) VALUES ('finance1', 'finance123', 'Finance Staff One', 'Finance_Staff');
INSERT INTO users (username, password, full_name, role) VALUES ('student1', 'student123', 'John Doe Student', 'Student');

CREATE TABLE IF NOT EXISTS employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    designation VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    base_salary DECIMAL(12, 2) NOT NULL,
    joined_date DATE NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    created_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS payroll (
    payroll_id INT AUTO_INCREMENT PRIMARY KEY,
    emp_id INT NOT NULL,
    month VARCHAR(20) NOT NULL,
    year INT NOT NULL,
    base_salary DECIMAL(12, 2) NOT NULL,
    allowances DECIMAL(12, 2) DEFAULT 0,
    deductions DECIMAL(12, 2) DEFAULT 0,
    net_salary DECIMAL(12, 2) NOT NULL,
    payment_date DATE,
    created_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
);

CREATE TABLE IF NOT EXISTS students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    roll_number VARCHAR(50) UNIQUE NOT NULL,
    course VARCHAR(100) NOT NULL,
    semester INT NOT NULL,
    admission_date DATE NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    status ENUM('Active', 'Inactive', 'Graduated') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Link students to user accounts
ALTER TABLE students ADD COLUMN user_id INT NULL AFTER student_id;
ALTER TABLE students ADD FOREIGN KEY (user_id) REFERENCES users(user_id);

-- Update existing student or add sample
INSERT INTO students (name, roll_number, course, semester, admission_date, email, phone, user_id) 
VALUES ('John Doe', 'STU001', 'Computer Science', 3, '2023-01-15', 'john.doe@college.edu', '9876543210', 
        (SELECT user_id FROM users WHERE username = 'student1'));

CREATE TABLE IF NOT EXISTS expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    expense_type VARCHAR(100) NOT NULL,
    amount DECIMAL(12, 2) NOT NULL,
    description TEXT,
    expense_date DATE NOT NULL,
    payment_status ENUM('Pending', 'Paid', 'Cancelled') DEFAULT 'Pending',
    reminder_sent BOOLEAN DEFAULT FALSE,
    created_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

CREATE TABLE IF NOT EXISTS backup_log (
    backup_id INT AUTO_INCREMENT PRIMARY KEY,
    backup_file VARCHAR(255) NOT NULL,
    performed_by VARCHAR(50),
    status VARCHAR(50),
    backup_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# ============================================================================
# DATABASE MANAGER
# ============================================================================
class DatabaseManager:
    @staticmethod
    def get_connection():
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            if connection.is_connected():
                return connection
        except Error as e:
            messagebox.showerror("Database Error", f"Connection error: {e}\n\nCheck DB_CONFIG!")
            return None
    
    @staticmethod
    def execute_query(query, params=None, fetch=False):
        connection = DatabaseManager.get_connection()
        if connection is None:
            return None
        
        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                cursor.close()
                connection.close()
                return result
            else:
                connection.commit()
                cursor.close()
                connection.close()
                return True
        except Error as e:
            messagebox.showerror("Query Error", f"Error: {e}")
            return None

# ============================================================================
# LOGIN WINDOW
# ============================================================================
class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Financial System - Login")
        self.root.geometry("500x600")
        self.root.configure(bg='#1a1a2e')
        self.root.resizable(False, False)
        
        self.center_window()
        self.logged_in_user = None
        self.user_role = None
        self.user_id = None
        
        self.create_login_ui()
        self.root.mainloop()
    
    def center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')
    
    def create_login_ui(self):
        header = tk.Frame(self.root, bg='#16213e', height=120)
        header.pack(fill='x')
        
        tk.Label(header, text="🔐", font=('Arial', 40),
                bg='#16213e', fg='#0f3460').pack(pady=(20, 0))
        tk.Label(header, text="Financial System", font=('Arial', 24, 'bold'),
                bg='#16213e', fg='#e94560').pack()
        
        login_frame = tk.Frame(self.root, bg='#1a1a2e')
        login_frame.pack(expand=True, pady=30)
        
        tk.Label(login_frame, text="Welcome Back!", font=('Arial', 18, 'bold'),
                bg='#1a1a2e', fg='white').pack(pady=(0, 30))
        
        # Role selection
        role_frame = tk.Frame(login_frame, bg='#1a1a2e')
        role_frame.pack(pady=10)
        tk.Label(role_frame, text="👥", font=('Arial', 16),
                bg='#1a1a2e', fg='#0f3460').pack(side='left', padx=(0, 10))
        self.role_var = tk.StringVar(value='Admin')
        role_menu = ttk.Combobox(role_frame, textvariable=self.role_var, 
                                values=['Admin', 'HR_Manager', 'Finance_Staff', 'Student'],
                                state='readonly', width=22, font=('Arial', 10))
        role_menu.pack(side='left')
        role_menu.bind('<<ComboboxSelected>>', self.on_role_change)
        
        user_frame = tk.Frame(login_frame, bg='#1a1a2e')
        user_frame.pack(pady=10)
        tk.Label(user_frame, text="👤", font=('Arial', 16),
                bg='#1a1a2e', fg='#0f3460').pack(side='left', padx=(0, 10))
        self.username_entry = tk.Entry(user_frame, font=('Arial', 12), width=25,
                                       bg='#16213e', fg='white', insertbackground='white',
                                       relief='flat', bd=5)
        self.username_entry.pack(side='left')
        
        pass_frame = tk.Frame(login_frame, bg='#1a1a2e')
        pass_frame.pack(pady=10)
        tk.Label(pass_frame, text="🔒", font=('Arial', 16),
                bg='#1a1a2e', fg='#0f3460').pack(side='left', padx=(0, 10))
        self.password_entry = tk.Entry(pass_frame, font=('Arial', 12), width=25, show='●',
                                       bg='#16213e', fg='white', insertbackground='white',
                                       relief='flat', bd=5)
        self.password_entry.pack(side='left')
        
        btn_frame = tk.Frame(login_frame, bg='#1a1a2e')
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="LOGIN", font=('Arial', 12, 'bold'),
                 bg='#e94560', fg='white', width=12, height=2,
                 cursor='hand2', relief='flat', command=self.login).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="EXIT", font=('Arial', 12, 'bold'),
                 bg='#0f3460', fg='white', width=12, height=2,
                 cursor='hand2', relief='flat', command=self.root.destroy).pack(side='left', padx=5)
        
        self.root.bind('<Return>', lambda e: self.login())
        
        # Demo accounts info
        demo_frame = tk.Frame(login_frame, bg='#1a1a2e')
        demo_frame.pack(pady=(20, 0))
        
        tk.Label(demo_frame, text="Demo Accounts:", 
                font=('Arial', 10, 'bold'), bg='#1a1a2e', fg='#e94560').pack()
        
        demo_info = [
            "Admin: admin / admin123",
            "HR: hr_manager / hr123", 
            "Finance: finance1 / finance123",
            "Student: student1 / student123"
        ]
        
        for info in demo_info:
            tk.Label(demo_frame, text=info, font=('Arial', 9), 
                    bg='#1a1a2e', fg='#888').pack()
    
    def on_role_change(self, event):
        # Auto-fill demo credentials based on role
        role_map = {
            'Admin': ('admin', 'admin123'),
            'HR_Manager': ('hr_manager', 'hr123'),
            'Finance_Staff': ('finance1', 'finance123'),
            'Student': ('student1', 'student123')
        }
        
        role = self.role_var.get()
        if role in role_map:
            username, password = role_map[role]
            self.username_entry.delete(0, tk.END)
            self.username_entry.insert(0, username)
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, password)
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter credentials!")
            return
        
        query = "SELECT user_id, username, full_name, role FROM users WHERE username = %s AND password = %s"
        result = DatabaseManager.execute_query(query, (username, password), fetch=True)
        
        if result:
            self.user_id = result[0][0]
            self.logged_in_user = result[0][1]
            self.user_role = result[0][3]
            full_name = result[0][2]
            
            messagebox.showinfo("Success", f"Welcome, {full_name}!\nRole: {self.user_role}")
            self.root.destroy()
            
            main_root = tk.Tk()
            FinancialManagementSystem(main_root, self.logged_in_user, self.user_role, self.user_id)
            main_root.mainloop()
        else:
            messagebox.showerror("Failed", "Invalid credentials!")
            self.password_entry.delete(0, tk.END)

# ============================================================================
# MAIN APPLICATION
# ============================================================================
class FinancialManagementSystem:
    def __init__(self, root, username, role, user_id):
        self.root = root
        self.username = username
        self.role = role
        self.user_id = user_id
        self.root.title(f"Financial System - {username} ({role})")
        self.root.geometry("1400x850")
        try:
            self.root.state('zoomed')
        except:
            pass
        self.root.configure(bg='#1a1a2e')
        
        self.create_header()
        self.create_main_menu()
    
    def create_header(self):
        header = tk.Frame(self.root, bg='#16213e', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg='#16213e')
        title_frame.pack(side='left', padx=30)
        
        tk.Label(title_frame, text="💼", font=('Arial', 28),
                bg='#16213e', fg='#e94560').pack(side='left', padx=(0, 10))
        tk.Label(title_frame, text="Financial Management System",
                font=('Arial', 22, 'bold'), bg='#16213e', fg='white').pack(side='left')
        
        user_frame = tk.Frame(header, bg='#16213e')
        user_frame.pack(side='right', padx=30)
        
        # Show role-specific color coding
        role_colors = {
            'Admin': '#e74c3c',
            'HR_Manager': '#3498db', 
            'Finance_Staff': '#f39c12',
            'Student': '#9b59b6'
        }
        role_color = role_colors.get(self.role, '#aaa')
        
        tk.Label(user_frame, text=f"👤 {self.username}",
                font=('Arial', 11, 'bold'), bg='#16213e', fg=role_color).pack(side='left', padx=10)
        tk.Label(user_frame, text=f"• {self.role}",
                font=('Arial', 10), bg='#16213e', fg='#aaa').pack(side='left', padx=5)
        
        tk.Button(user_frame, text="Logout", bg='#e94560', fg='white',
                 font=('Arial', 10, 'bold'), relief='flat',
                 cursor='hand2', command=self.logout, padx=20, pady=5).pack(side='left', padx=(20, 0))
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure?"):
            self.root.destroy()
            LoginWindow()
    
    def create_main_menu(self):
        self.clear_content()
        
        menu_container = tk.Frame(self.root, bg='#1a1a2e')
        menu_container.pack(expand=True, fill='both')
        
        tk.Label(menu_container, text=f"Welcome, {self.username}", 
                font=('Arial', 28, 'bold'), bg='#1a1a2e', fg='white').pack(pady=(30, 10))
        tk.Label(menu_container, text=f"Role: {self.role}", 
                font=('Arial', 16), bg='#1a1a2e', fg='#e94560').pack(pady=(0, 40))
        
        buttons_frame = tk.Frame(menu_container, bg='#1a1a2e')
        buttons_frame.pack(expand=True)
        
        # Define buttons based on user role
        if self.role == 'Admin':
            buttons = [
                ("📊 Dashboard", '#9b59b6', self.open_dashboard),
                ("💼 Payroll Management", '#3498db', self.open_payroll_module),
                ("🎓 Student Expenses", '#e74c3c', self.open_expense_module),
                ("📈 Reports", '#f39c12', self.open_reports),
                ("👥 User Management", '#1abc9c', self.open_user_management),
                ("💾 Backup", '#1abc9c', self.open_backup),
            ]
        elif self.role == 'HR_Manager':
            buttons = [
                ("📊 Dashboard", '#9b59b6', self.open_dashboard),
                ("💼 Payroll Management", '#3498db', self.open_payroll_module),
                ("📈 Reports", '#f39c12', self.open_reports),
            ]
        elif self.role == 'Finance_Staff':
            buttons = [
                ("📊 Dashboard", '#9b59b6', self.open_dashboard),
                ("🎓 Student Expenses", '#e74c3c', self.open_expense_module),
                ("📈 Reports", '#f39c12', self.open_reports),
            ]
        elif self.role == 'Student':
            buttons = [
                ("📊 My Dashboard", '#9b59b6', self.open_student_dashboard),
                ("💸 My Expenses", '#e74c3c', self.open_student_expenses),
                ("📄 My Profile", '#3498db', self.open_student_profile),
            ]
        else:
            buttons = [
                ("📊 Dashboard", '#9b59b6', self.open_dashboard),
            ]
        
        for text, color, command in buttons:
            tk.Button(buttons_frame, text=text, font=('Arial', 14, 'bold'),
                     bg=color, fg='white', width=35, height=2,
                     cursor='hand2', relief='flat', command=command).pack(pady=12)
    
    def clear_content(self):
        for widget in self.root.winfo_children():
            if widget != self.root.winfo_children()[0]:
                widget.destroy()
        
    
    def clear_entries(self, entries_dict):
        for entry in entries_dict.values():
            if isinstance(entry, tk.Entry):
                entry.delete(0, tk.END)
            elif isinstance(entry, ttk.Combobox):
                entry.set('')
    
    # ========================================================================
    # STUDENT-SPECIFIC MODULES
    # ========================================================================
    def open_student_dashboard(self):
    self.clear_content()
    
    container = tk.Frame(self.root, bg='#ecf0f1')
    container.pack(fill='both', expand=True)
    
    tk.Button(container, text="← Back", command=self.create_main_menu,
             bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
             relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
    
    tk.Label(container, text="🎓 Student Dashboard", font=('Arial', 24, 'bold'),
            bg='#ecf0f1').pack(pady=20)
    
    # First, get the student's full name from users table
    user_query = "SELECT full_name FROM users WHERE username = %s"
    user_result = DatabaseManager.execute_query(user_query, (self.username,), fetch=True)
    
    if not user_result:
        tk.Label(container, text="Student information not found!", font=('Arial', 14),
                bg='#ecf0f1', fg='red').pack(pady=50)
        return
    
    student_name = user_result[0][0]
    
    # Get student's details and expenses
    query = """SELECT s.name, s.roll_number, s.course, s.semester, 
                      COALESCE(SUM(CASE WHEN e.payment_status = 'Pending' THEN e.amount ELSE 0 END), 0) as pending,
                      COALESCE(SUM(CASE WHEN e.payment_status = 'Paid' THEN e.amount ELSE 0 END), 0) as paid
               FROM students s 
               LEFT JOIN expenses e ON s.student_id = e.student_id 
               WHERE s.name = %s 
               GROUP BY s.student_id, s.name, s.roll_number, s.course, s.semester"""
    
    result = DatabaseManager.execute_query(query, (student_name,), fetch=True)
    
    if result:
        name, roll, course, sem, pending, paid = result[0]
        
        info_frame = tk.Frame(container, bg='white', relief='raised', bd=2)
        info_frame.pack(pady=20, padx=50, fill='x')
        
        info_text = f"""Student Name: {name}
Roll Number: {roll}
Course: {course}
Semester: {sem}

Pending Payments: ₹{pending:,.2f}
Paid Amount: ₹{paid:,.2f}
Total Expenses: ₹{pending + paid:,.2f}"""
        
        tk.Label(info_frame, text=info_text, font=('Arial', 12), 
                bg='white', justify='left').pack(pady=20, padx=20)
    else:
        # Student exists in users but not in students table
        tk.Label(container, text=f"Welcome {student_name}!\n\nStudent record not found in database.\nPlease contact administrator.", 
                font=('Arial', 14), bg='#ecf0f1', fg='red', justify='center').pack(pady=50)
    
    def open_student_expenses(self):
    self.clear_content()
    
    container = tk.Frame(self.root, bg='#ecf0f1')
    container.pack(fill='both', expand=True)
    
    tk.Button(container, text="← Back", command=self.create_main_menu,
             bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
             relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
    
    tk.Label(container, text="💸 My Expense History", font=('Arial', 20, 'bold'),
            bg='#ecf0f1').pack(pady=10)
    
    # First get the student's full name from users table
    user_query = "SELECT full_name FROM users WHERE username = %s"
    user_result = DatabaseManager.execute_query(user_query, (self.username,), fetch=True)
    
    if not user_result:
        messagebox.showerror("Error", "Student profile not found!")
        self.create_main_menu()
        return
    
    student_name = user_result[0][0]
    
    # Get student ID using the name
    student_query = "SELECT student_id FROM students WHERE name = %s"
    student_result = DatabaseManager.execute_query(student_query, (student_name,), fetch=True)
    
    if not student_result:
        messagebox.showerror("Error", "Student record not found in database!")
        self.create_main_menu()
        return
    
    student_id = student_result[0][0]
    
    # Expense list
    list_frame = tk.Frame(container, bg='white')
    list_frame.pack(fill='both', expand=True, padx=20, pady=10)
    
    columns = ('ID', 'Type', 'Amount', 'Description', 'Date', 'Status')
    self.student_expense_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
    
    for col in columns:
        self.student_expense_tree.heading(col, text=col)
        self.student_expense_tree.column(col, width=120)
    
    scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_expense_tree.yview)
    self.student_expense_tree.configure(yscrollcommand=scrollbar.set)
    
    self.student_expense_tree.pack(side='left', fill='both', expand=True)
    scrollbar.pack(side='right', fill='y')
    
    # Load student expenses
    self.load_student_expenses(student_id)

def load_student_expenses(self, student_id):
    """Load expenses for a specific student"""
    # Clear existing items
    for item in self.student_expense_tree.get_children():
        self.student_expense_tree.delete(item)
    
    # Query to get student expenses
    query = """SELECT expense_id, expense_type, amount, description, 
                      expense_date, payment_status 
               FROM expenses 
               WHERE student_id = %s 
               ORDER BY expense_date DESC"""
    
    results = DatabaseManager.execute_query(query, (student_id,), fetch=True)
    
    if results:
        for row in results:
            self.student_expense_tree.insert('', 'end', values=row)
    else:
        # Show message if no expenses found
        self.student_expense_tree.insert('', 'end', values=('', 'No expenses found', '', '', '', ''))
    
    def load_student_expenses(self, student_id):
        for item in self.student_expense_tree.get_children():
            self.student_expense_tree.delete(item)
        
        query = """SELECT expense_id, expense_type, amount, description, expense_date, payment_status 
                   FROM expenses WHERE student_id = %s ORDER BY expense_date DESC"""
        results = DatabaseManager.execute_query(query, (student_id,), fetch=True)
        
        if results:
            for row in results:
                self.student_expense_tree.insert('', 'end', values=row)
    
    def open_student_profile(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="📄 My Profile", font=('Arial', 20, 'bold'),
                bg='#ecf0f1').pack(pady=10)
        
        # Get student data
        query = """SELECT s.student_id, s.name, s.roll_number, s.course, s.semester, 
                          s.admission_date, s.email, s.phone, s.status
                   FROM students s WHERE s.user_id = %s"""
        student_data = DatabaseManager.execute_query(query, (self.user_id,), fetch=True)
        
        if not student_data:
            messagebox.showerror("Error", "Student profile not found!")
            self.create_main_menu()
            return
        
        student = student_data[0]
        
        profile_frame = tk.Frame(container, bg='white', relief='raised', bd=2, padx=30, pady=20)
        profile_frame.pack(fill='both', expand=True, padx=50, pady=20)
        
        fields = [
            ("Student ID", student[0]),
            ("Name", student[1]),
            ("Roll Number", student[2]),
            ("Course", student[3]),
            ("Semester", student[4]),
            ("Admission Date", student[5]),
            ("Email", student[6]),
            ("Phone", student[7]),
            ("Status", student[8]),
            ("Username", self.username)
        ]
        
        for i, (label, value) in enumerate(fields):
            tk.Label(profile_frame, text=label + ":", font=('Arial', 12, 'bold'),
                    bg='white', fg='#333').grid(row=i, column=0, sticky='w', pady=8, padx=10)
            tk.Label(profile_frame, text=str(value), font=('Arial', 12),
                    bg='white', fg='#666').grid(row=i, column=1, sticky='w', pady=8, padx=10)
    
    # ========================================================================
    # USER MANAGEMENT (Admin only)
    # ========================================================================
    def open_user_management(self):
        if self.role != 'Admin':
            messagebox.showerror("Access Denied", "Only Administrators can access user management!")
            return
            
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="👥 User Management", font=('Arial', 20, 'bold'),
                bg='#ecf0f1').pack(pady=10)
        
        # Input Frame
        input_frame = tk.LabelFrame(container, text="Add New User", font=('Arial', 12, 'bold'),
                                   bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        fields = ['Username', 'Password', 'Full Name', 'Role']
        self.user_entries = {}
        
        for i, field in enumerate(fields):
            tk.Label(input_frame, text=field + ":", bg='white',
                    font=('Arial', 10)).grid(row=i, column=0, sticky='w', pady=5, padx=5)
            
            if field == 'Role':
                entry = ttk.Combobox(input_frame, values=['Admin', 'HR_Manager', 'Finance_Staff', 'Student'],
                                    width=27, font=('Arial', 10))
                entry.set('Finance_Staff')
            else:
                entry = tk.Entry(input_frame, width=30, font=('Arial', 10))
            
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.user_entries[field] = entry
        
        tk.Button(input_frame, text="Add User", bg='#27ae60', fg='white',
                 command=self.add_user).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Users List
        list_frame = tk.Frame(container, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Username', 'Full Name', 'Role', 'Created')
        self.user_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scrollbar.set)
        
        self.user_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_users()
    
    def add_user(self):
        try:
            username = self.user_entries['Username'].get().strip()
            password = self.user_entries['Password'].get().strip()
            full_name = self.user_entries['Full Name'].get().strip()
            role = self.user_entries['Role'].get()
            
            if not all([username, password, full_name, role]):
                messagebox.showwarning("Error", "All fields are required!")
                return
            
            query = "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, %s)"
            
            if DatabaseManager.execute_query(query, (username, password, full_name, role)):
                messagebox.showinfo("Success", f"User '{username}' added successfully!")
                self.clear_entries(self.user_entries)
                self.load_users()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add user: {e}")
    
    def load_users(self):
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT user_id, username, full_name, role, created_at FROM users ORDER BY user_id", fetch=True)
        if results:
            for row in results:
                self.user_tree.insert('', 'end', values=row)

    # ========================================================================
    # DASHBOARD MODULE (Modified for role-based data)
    # ========================================================================
    def open_dashboard(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="📊 Dashboard & Analytics", font=('Arial', 24, 'bold'),
                bg='#ecf0f1').pack(pady=20)
        
        # Role-specific welcome message
        welcome_text = f"Welcome, {self.username} ({self.role})"
        tk.Label(container, text=welcome_text, font=('Arial', 16),
                bg='#ecf0f1', fg='#666').pack(pady=(0, 20))
        
        # Statistics Cards - role-based data
        stats_frame = tk.Frame(container, bg='#ecf0f1')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        if self.role in ['Admin', 'HR_Manager']:
            emp_count = DatabaseManager.execute_query("SELECT COUNT(*) FROM employees WHERE status='Active'", fetch=True)
            total_payroll = DatabaseManager.execute_query("SELECT SUM(net_salary) FROM payroll WHERE year=YEAR(CURDATE())", fetch=True)
        
        if self.role in ['Admin', 'Finance_Staff']:
            student_count = DatabaseManager.execute_query("SELECT COUNT(*) FROM students WHERE status='Active'", fetch=True)
            pending = DatabaseManager.execute_query("SELECT SUM(amount) FROM expenses WHERE payment_status='Pending'", fetch=True)
        
        # Define stats based on role
        stats = []
        if self.role == 'Admin':
            stats = [
                ("Total Employees", emp_count[0][0] if emp_count else 0, '#3498db'),
                ("Active Students", student_count[0][0] if student_count else 0, '#e74c3c'),
                ("Annual Payroll", f"₹{total_payroll[0][0]:,.0f}" if total_payroll and total_payroll[0][0] else "₹0", '#27ae60'),
                ("Pending Expenses", f"₹{pending[0][0]:,.0f}" if pending and pending[0][0] else "₹0", '#f39c12'),
            ]
        elif self.role == 'HR_Manager':
            stats = [
                ("Total Employees", emp_count[0][0] if emp_count else 0, '#3498db'),
                ("Annual Payroll", f"₹{total_payroll[0][0]:,.0f}" if total_payroll and total_payroll[0][0] else "₹0", '#27ae60'),
                ("My Actions", "Payroll Mgmt", '#9b59b6'),
                ("Department", "Human Resources", '#1abc9c'),
            ]
        elif self.role == 'Finance_Staff':
            stats = [
                ("Active Students", student_count[0][0] if student_count else 0, '#e74c3c'),
                ("Pending Expenses", f"₹{pending[0][0]:,.0f}" if pending and pending[0][0] else "₹0", '#f39c12'),
                ("My Actions", "Expense Tracking", '#9b59b6'),
                ("Department", "Finance", '#1abc9c'),
            ]
        
        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=2,
                           highlightbackground=color, highlightthickness=3)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='ew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=('Arial', 12),
                    bg='white', fg='#555').pack(pady=(15, 5))
            tk.Label(card, text=str(value), font=('Arial', 16, 'bold'),
                    bg='white', fg=color).pack(pady=(5, 15), padx=20)

    # ========================================================================
    # PAYROLL MODULE
    # ========================================================================
    def open_payroll_module(self):
        if self.role not in ['Admin', 'HR_Manager']:
            messagebox.showerror("Access Denied", "Only Admin and HR Managers can access payroll!")
            return
            
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="💼 Payroll Management", font=('Arial', 20, 'bold'),
                bg='#ecf0f1').pack(pady=10)
        
        notebook = ttk.Notebook(container)
        notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.create_employee_tab(notebook)
        self.create_payroll_tab(notebook)
    
    def create_employee_tab(self, notebook):
        tab = tk.Frame(notebook, bg='white')
        notebook.add(tab, text='Employee Management')
        # Search Frame
        search_frame = tk.Frame(tab, bg='#ecf0f1')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="Search:", bg='#ecf0f1', font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        self.emp_search = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.emp_search.pack(side='left', padx=5)
        tk.Button(search_frame, text="Search", bg='#3498db', fg='white',
                 command=self.search_employees).pack(side='left', padx=5)
        tk.Button(search_frame, text="Clear", bg='#95a5a6', fg='white',
                 command=lambda: [self.emp_search.delete(0, tk.END), self.load_employees()]).pack(side='left', padx=5)
        tk.Button(search_frame, text="Export Excel", bg='#27ae60', fg='white',
                 command=self.export_employees).pack(side='right', padx=5)
        
        # Input Frame
        input_frame = tk.LabelFrame(tab, text="Add Employee", font=('Arial', 12, 'bold'),
                                   bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=10, pady=10)
        
        fields = ['Name', 'Designation', 'Department', 'Base Salary', 
                 'Email', 'Phone', 'Joined Date (YYYY-MM-DD)']
        self.emp_entries = {}
        
        for i, field in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=field + ":", bg='white', 
                    font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            entry = tk.Entry(input_frame, width=25, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.emp_entries[field] = entry
        
        tk.Button(input_frame, text="Add Employee", bg='#27ae60', fg='white',
                 command=self.add_employee).grid(row=4, column=0, columnspan=4, pady=10)
        
        # List Frame
        list_frame = tk.Frame(tab, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Name', 'Designation', 'Department', 'Salary', 
                  'Email', 'Phone', 'Joined', 'Status', 'Created By')
        self.emp_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.emp_tree.heading(col, text=col)
            self.emp_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.emp_tree.yview)
        self.emp_tree.configure(yscrollcommand=scrollbar.set)
        
        self.emp_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        tk.Button(list_frame, text="Refresh", bg='#3498db', fg='white',
                 command=self.load_employees).pack(pady=5)
        
        self.load_employees()
    
    def search_employees(self):
        term = self.emp_search.get().strip()
        if not term:
            self.load_employees()
            return
        
        for item in self.emp_tree.get_children():
            self.emp_tree.delete(item)
        
        query = """SELECT * FROM employees 
                  WHERE name LIKE %s OR department LIKE %s OR designation LIKE %s
                  ORDER BY emp_id DESC"""
        results = DatabaseManager.execute_query(query, (f'%{term}%', f'%{term}%', f'%{term}%'), fetch=True)
        
        if results:
            for row in results:
                self.emp_tree.insert('', 'end', values=row)
        else:
            messagebox.showinfo("Search", "No employees found!")
    
    def export_employees(self):
        try:
            results = DatabaseManager.execute_query("SELECT * FROM employees", fetch=True)
            if not results:
                messagebox.showinfo("Export", "No data!")
                return
            
            df = pd.DataFrame(results, columns=['ID', 'Name', 'Designation', 'Department', 
                                               'Salary', 'Joined', 'Email', 'Phone', 'Status', 'Created By'])
            
            file_path = filedialog.asksaveasfilename(
                defaultextension='.xlsx',
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"employees_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Success", "Exported successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    
    def add_employee(self):
        try:
            name = self.emp_entries['Name'].get().strip()
            designation = self.emp_entries['Designation'].get().strip()
            department = self.emp_entries['Department'].get().strip()
            salary = float(self.emp_entries['Base Salary'].get())
            email = self.emp_entries['Email'].get().strip()
            phone = self.emp_entries['Phone'].get().strip()
            joined = self.emp_entries['Joined Date (YYYY-MM-DD)'].get().strip()
            
            if not all([name, designation, department, salary, joined]):
                messagebox.showwarning("Error", "Fill required fields!")
                return
            
            datetime.strptime(joined, '%Y-%m-%d')  # Validate date
            
            query = """INSERT INTO employees (name, designation, department, base_salary, 
                      email, phone, joined_date, created_by) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (name, designation, department, salary, email, phone, joined, self.username)):
                messagebox.showinfo("Success", f"Employee '{name}' added!")
                self.clear_entries(self.emp_entries)
                self.load_employees()
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
    
    def load_employees(self):
        for item in self.emp_tree.get_children():
            self.emp_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT * FROM employees ORDER BY emp_id DESC", fetch=True)
        if results:
            for row in results:
                self.emp_tree.insert('', 'end', values=row)
    
    def create_payroll_tab(self, notebook):
        tab = tk.Frame(notebook, bg='white')
        notebook.add(tab, text='Payroll Processing')
        
        # Input Frame
        input_frame = tk.LabelFrame(tab, text="Generate Payroll", 
                                   font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=10, pady=10)
        
        fields = ['Employee ID', 'Month', 'Year', 'Allowances', 'Deductions', 'Payment Date (YYYY-MM-DD)']
        self.payroll_entries = {}
        
        for i, field in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=field + ":", bg='white',
                    font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            entry = tk.Entry(input_frame, width=20, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.payroll_entries[field] = entry
        
        tk.Button(input_frame, text="Generate Payroll", bg='#27ae60', fg='white',
                 command=self.generate_payroll).grid(row=3, column=0, columnspan=4, pady=10)
        
        # List Frame
        list_frame = tk.Frame(tab, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Emp ID', 'Month', 'Year', 'Base', 'Allow', 'Deduct', 'Net', 'Date', 'Created By')
        self.payroll_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.payroll_tree.heading(col, text=col)
            self.payroll_tree.column(col, width=90)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.payroll_tree.yview)
        self.payroll_tree.configure(yscrollcommand=scrollbar.set)
        
        self.payroll_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        tk.Button(list_frame, text="Refresh", bg='#3498db', fg='white',
                 command=self.load_payroll).pack(pady=5)
        
        self.load_payroll()
    
    def generate_payroll(self):
        try:
            emp_id = int(self.payroll_entries['Employee ID'].get())
            month = self.payroll_entries['Month'].get().strip()
            year = int(self.payroll_entries['Year'].get())
            allowances = float(self.payroll_entries['Allowances'].get() or 0)
            deductions = float(self.payroll_entries['Deductions'].get() or 0)
            payment_date = self.payroll_entries['Payment Date (YYYY-MM-DD)'].get().strip()
            
            datetime.strptime(payment_date, '%Y-%m-%d')  # Validate
            
            result = DatabaseManager.execute_query("SELECT base_salary, name FROM employees WHERE emp_id = %s", 
                                                   (emp_id,), fetch=True)
            if not result:
                messagebox.showerror("Error", "Employee not found!")
                return
            
            base_salary = float(result[0][0])
            emp_name = result[0][1]
            net_salary = base_salary + allowances - deductions
            
            query = """INSERT INTO payroll (emp_id, month, year, base_salary, allowances, 
                      deductions, net_salary, payment_date, created_by)
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (emp_id, month, year, base_salary, 
                                                     allowances, deductions, net_salary, 
                                                     payment_date, self.username)):
                messagebox.showinfo("Success", f"Payroll generated for {emp_name}\nNet: ₹{net_salary:,.2f}")
                self.clear_entries(self.payroll_entries)
                self.load_payroll()
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def load_payroll(self):
        for item in self.payroll_tree.get_children():
            self.payroll_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT * FROM payroll ORDER BY payroll_id DESC LIMIT 100", fetch=True)
        if results:
            for row in results:
                self.payroll_tree.insert('', 'end', values=row)

    # ========================================================================
    # STUDENT EXPENSE MODULE
    # ========================================================================
    def open_expense_module(self):
        if self.role not in ['Admin', 'Finance_Staff']:
            messagebox.showerror("Access Denied", "Only Admin and Finance Staff can access expense management!")
            return
            
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="🎓 Student Expense Tracking", font=('Arial', 20, 'bold'),
                bg='#ecf0f1').pack(pady=10)
        
        notebook = ttk.Notebook(container)
        notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.create_student_tab(notebook)
        self.create_expense_tab(notebook)
    
    def create_student_tab(self, notebook):
        tab = tk.Frame(notebook, bg='white')
        notebook.add(tab, text='Student Management')
        
        # Search Frame
        search_frame = tk.Frame(tab, bg='#ecf0f1')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="Search:", bg='#ecf0f1', font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        self.student_search = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.student_search.pack(side='left', padx=5)
        tk.Button(search_frame, text="Search", bg='#3498db', fg='white',
                 command=self.search_students).pack(side='left', padx=5)
        tk.Button(search_frame, text="Clear", bg='#95a5a6', fg='white',
                 command=lambda: [self.student_search.delete(0, tk.END), self.load_students()]).pack(side='left', padx=5)
        tk.Button(search_frame, text="Export Excel", bg='#27ae60', fg='white',
                 command=self.export_students).pack(side='right', padx=5)
        
        # Input Frame
        input_frame = tk.LabelFrame(tab, text="Add Student", font=('Arial', 12, 'bold'),
                                   bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=10, pady=10)
        
        fields = ['Name', 'Roll Number', 'Course', 'Semester', 
                 'Email', 'Phone', 'Admission Date (YYYY-MM-DD)']
        self.student_entries = {}
        
        for i, field in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=field + ":", bg='white',
                    font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            entry = tk.Entry(input_frame, width=25, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.student_entries[field] = entry
        
        tk.Button(input_frame, text="Add Student", bg='#27ae60', fg='white',
                 command=self.add_student).grid(row=4, column=0, columnspan=4, pady=10)
        
        # List Frame
        list_frame = tk.Frame(tab, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Name', 'Roll No', 'Course', 'Sem', 'Email', 'Phone', 'Admission', 'Status')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        tk.Button(list_frame, text="Refresh", bg='#3498db', fg='white',
                 command=self.load_students).pack(pady=5)
        
        self.load_students()
    
    def search_students(self):
        term = self.student_search.get().strip()
        if not term:
            self.load_students()
            return
        
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        query = """SELECT student_id, name, roll_number, course, semester, admission_date, email, phone, status 
                  FROM students 
                  WHERE name LIKE %s OR roll_number LIKE %s OR course LIKE %s
                  ORDER BY student_id DESC"""
        results = DatabaseManager.execute_query(query, (f'%{term}%', f'%{term}%', f'%{term}%'), fetch=True)
        
        if results:
            for row in results:
                self.student_tree.insert('', 'end', values=row)
        else:
            messagebox.showinfo("Search", "No students found!")
    
    def export_students(self):
        try:
            query = "SELECT student_id, name, roll_number, course, semester, admission_date, email, phone, status FROM students"
            results = DatabaseManager.execute_query(query, fetch=True)
            if not results:
                messagebox.showinfo("Export", "No data!")
                return
            
            df = pd.DataFrame(results, columns=['ID', 'Name', 'Roll Number', 'Course', 
                                               'Semester', 'Admission Date', 'Email', 'Phone', 'Status'])
            
            file_path = filedialog.asksaveasfilename(
                defaultextension='.xlsx',
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"students_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Success", "Exported successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    
    def add_student(self):
        try:
            name = self.student_entries['Name'].get().strip()
            roll = self.student_entries['Roll Number'].get().strip()
            course = self.student_entries['Course'].get().strip()
            semester = int(self.student_entries['Semester'].get())
            email = self.student_entries['Email'].get().strip()
            phone = self.student_entries['Phone'].get().strip()
            admission = self.student_entries['Admission Date (YYYY-MM-DD)'].get().strip()
            
            if not all([name, roll, course, semester, admission]):
                messagebox.showwarning("Error", "Fill required fields!")
                return
            
            datetime.strptime(admission, '%Y-%m-%d')  # Validate date
            
            query = """INSERT INTO students (name, roll_number, course, semester, 
                      email, phone, admission_date) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (name, roll, course, semester, email, phone, admission)):
                messagebox.showinfo("Success", f"Student '{name}' added!")
                self.clear_entries(self.student_entries)
                self.load_students()
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")
    
    def load_students(self):
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        query = "SELECT student_id, name, roll_number, course, semester, admission_date, email, phone, status FROM students ORDER BY student_id DESC"
        results = DatabaseManager.execute_query(query, fetch=True)
        if results:
            for row in results:
                self.student_tree.insert('', 'end', values=row)
    
    def create_expense_tab(self, notebook):
        tab = tk.Frame(notebook, bg='white')
        notebook.add(tab, text='Expense Tracking')
        
        # Filter Frame
        filter_frame = tk.Frame(tab, bg='#ecf0f1')
        filter_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(filter_frame, text="Status Filter:", bg='#ecf0f1', font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        self.expense_filter = ttk.Combobox(filter_frame, values=['All', 'Pending', 'Paid', 'Cancelled'],
                                          width=15, font=('Arial', 10))
        self.expense_filter.set('All')
        self.expense_filter.pack(side='left', padx=5)
        tk.Button(filter_frame, text="Filter", bg='#3498db', fg='white',
                 command=self.filter_expenses).pack(side='left', padx=5)
        tk.Button(filter_frame, text="Export Excel", bg='#27ae60', fg='white',
                 command=self.export_expenses).pack(side='right', padx=5)
        
        # Input Frame
        input_frame = tk.LabelFrame(tab, text="Add Expense", font=('Arial', 12, 'bold'),
                                   bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=10, pady=10)
        
        fields = ['Student ID', 'Expense Type', 'Amount', 'Description', 
                 'Expense Date (YYYY-MM-DD)', 'Payment Status']
        self.expense_entries = {}
        
        for i, field in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=field + ":", bg='white',
                    font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            
            if field == 'Payment Status':
                entry = ttk.Combobox(input_frame, values=['Pending', 'Paid', 'Cancelled'],
                                    width=23, font=('Arial', 10))
                entry.set('Pending')
            else:
                entry = tk.Entry(input_frame, width=25, font=('Arial', 10))
            
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.expense_entries[field] = entry
        
        tk.Button(input_frame, text="Add Expense", bg='#27ae60', fg='white',
                 command=self.add_expense).grid(row=3, column=0, columnspan=4, pady=10)
        
        # List Frame
        list_frame = tk.Frame(tab, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Student ID', 'Type', 'Amount', 'Description', 'Date', 'Status', 'Reminder', 'Created By')
        self.expense_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.expense_tree.heading(col, text=col)
            self.expense_tree.column(col, width=90)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.expense_tree.yview)
        self.expense_tree.configure(yscrollcommand=scrollbar.set)
        
        self.expense_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        tk.Button(list_frame, text="Refresh", bg='#3498db', fg='white',
                 command=self.load_expenses).pack(pady=5)
        
        self.load_expenses()
    
    def filter_expenses(self):
        status = self.expense_filter.get()
        
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        if status == 'All':
            query = "SELECT * FROM expenses ORDER BY expense_id DESC"
            results = DatabaseManager.execute_query(query, fetch=True)
        else:
            query = "SELECT * FROM expenses WHERE payment_status = %s ORDER BY expense_id DESC"
            results = DatabaseManager.execute_query(query, (status,), fetch=True)
        
        if results:
            for row in results:
                self.expense_tree.insert('', 'end', values=row)
    
    def export_expenses(self):
        try:
            results = DatabaseManager.execute_query("SELECT * FROM expenses ORDER BY expense_id DESC", fetch=True)
            if not results:
                messagebox.showinfo("Export", "No data!")
                return
            
            df = pd.DataFrame(results, columns=['ID', 'Student ID', 'Type', 'Amount',
                                               'Description', 'Date', 'Status', 'Reminder Sent', 'Created By'])
            
            file_path = filedialog.asksaveasfilename(
                defaultextension='.xlsx',
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"expenses_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Success", "Exported successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    
    def add_expense(self):
        try:
            student_id = int(self.expense_entries['Student ID'].get())
            exp_type = self.expense_entries['Expense Type'].get().strip()
            amount = float(self.expense_entries['Amount'].get())
            description = self.expense_entries['Description'].get().strip()
            exp_date = self.expense_entries['Expense Date (YYYY-MM-DD)'].get().strip()
            status = self.expense_entries['Payment Status'].get()
            
            if not all([student_id, exp_type, amount, exp_date]):
                messagebox.showwarning("Error", "Fill required fields!")
                return
            
            datetime.strptime(exp_date, '%Y-%m-%d')  # Validate
            
            # Check student exists
            check = DatabaseManager.execute_query("SELECT name FROM students WHERE student_id = %s", 
                                                 (student_id,), fetch=True)
            if not check:
                messagebox.showerror("Error", "Student ID not found!")
                return
            
            query = """INSERT INTO expenses (student_id, expense_type, amount, description, 
                      expense_date, payment_status, created_by)
                      VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (student_id, exp_type, amount, description, 
                                                     exp_date, status, self.username)):
                messagebox.showinfo("Success", f"Expense added for {check[0][0]}!")
                self.clear_entries(self.expense_entries)
                self.load_expenses()
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")
    
    def load_expenses(self):
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT * FROM expenses ORDER BY expense_id DESC LIMIT 200", fetch=True)
        if results:
            for row in results:
                self.expense_tree.insert('', 'end', values=row)

    # ========================================================================
    # REPORTS MODULE - FIXED COLUMN COUNTS
    # ========================================================================
    def open_reports(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#1a1a2e')
        container.pack(expand=True, fill='both')
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=20)
        
        tk.Label(container, text="📈 Reports & Analytics", font=('Arial', 24, 'bold'),
                bg='#1a1a2e', fg='white').pack(pady=30)
        
        buttons = [
            ("📊 Employee Report", self.employee_report, '#3498db'),
            ("💰 Payroll Report", self.payroll_report, '#27ae60'),
            ("🎓 Student Report", self.student_report, '#e74c3c'),
            ("💸 Expense Report", self.expense_report, '#f39c12'),
            ("📉 Pending Payments", self.pending_report, '#9b59b6'),
        ]
        
        for text, command, color in buttons:
            tk.Button(container, text=text, font=('Arial', 13),
                     bg=color, fg='white', width=30, height=2,
                     cursor='hand2', command=command).pack(pady=10)

    def employee_report(self):
        # Employees table has 10 columns: emp_id, name, designation, department, base_salary, 
        # joined_date, email, phone, status, created_at, created_by
        results = DatabaseManager.execute_query("SELECT * FROM employees ORDER BY emp_id DESC", fetch=True)
        if not results:
            messagebox.showinfo("Report", "No employee data found!")
            return
        
        df = pd.DataFrame(results, columns=[
            'ID', 'Name', 'Designation', 'Department', 'Base Salary', 
            'Joined Date', 'Email', 'Phone', 'Status', 'Created At'
        ])
        self.save_report(df, "employee_report")

    def payroll_report(self):
        # Payroll table has 11 columns: payroll_id, emp_id, month, year, base_salary,
        # allowances, deductions, net_salary, payment_date, created_by, created_at
        results = DatabaseManager.execute_query("SELECT * FROM payroll ORDER BY payroll_id DESC", fetch=True)
        if not results:
            messagebox.showinfo("Report", "No payroll data found!")
            return
        
        df = pd.DataFrame(results, columns=[
            'Payroll ID', 'Employee ID', 'Month', 'Year', 'Base Salary',
            'Allowances', 'Deductions', 'Net Salary', 'Payment Date', 
            'Created By', 'Created At'
        ])
        self.save_report(df, "payroll_report")

    def student_report(self):
        # Students table has 10 columns: student_id, user_id, name, roll_number, course, 
        # semester, admission_date, email, phone, status, created_at
        query = """
        SELECT student_id, name, roll_number, course, semester, 
               admission_date, email, phone, status, created_at 
        FROM students ORDER BY student_id DESC
        """
        results = DatabaseManager.execute_query(query, fetch=True)
        if not results:
            messagebox.showinfo("Report", "No student data found!")
            return
        
        df = pd.DataFrame(results, columns=[
            'Student ID', 'Name', 'Roll Number', 'Course', 'Semester',
            'Admission Date', 'Email', 'Phone', 'Status', 'Created At'
        ])
        self.save_report(df, "student_report")

    def expense_report(self):
        # Expenses table has 10 columns: expense_id, student_id, expense_type, amount,
        # description, expense_date, payment_status, reminder_sent, created_by, created_at
        results = DatabaseManager.execute_query("SELECT * FROM expenses ORDER BY expense_id DESC", fetch=True)
        if not results:
            messagebox.showinfo("Report", "No expense data found!")
            return
        
        df = pd.DataFrame(results, columns=[
            'Expense ID', 'Student ID', 'Expense Type', 'Amount', 'Description',
            'Expense Date', 'Payment Status', 'Reminder Sent', 'Created By', 'Created At'
        ])
        self.save_report(df, "expense_report")

    def pending_report(self):
        query = """
        SELECT s.student_id, s.name, s.roll_number, s.email, 
               e.expense_type, e.amount, e.expense_date, e.created_at,
               e.expense_id, e.payment_status
        FROM expenses e
        JOIN students s ON e.student_id = s.student_id
        WHERE e.payment_status = 'Pending'
        ORDER BY e.expense_date DESC
        """
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if not results:
            messagebox.showinfo("Report", "No pending payments found!")
            return
        
        df = pd.DataFrame(results, columns=[
            'Student ID', 'Student Name', 'Roll Number', 'Email',
            'Expense Type', 'Amount', 'Expense Date', 'Created At',
            'Expense ID', 'Payment Status'
        ])
        self.save_report(df, "pending_payments")

    def save_report(self, df, filename):
        file_path = filedialog.asksaveasfilename(
            defaultextension='.xlsx',
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")],
            initialfile=f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M')}"
        )
        
        if file_path:
            try:
                if file_path.endswith('.csv'):
                    df.to_csv(file_path, index=False)
                else:
                    df.to_excel(file_path, index=False)
                
                messagebox.showinfo("Success", f"Report saved successfully!\n\nLocation: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save report:\n{e}")

    # ========================================================================
    # BACKUP MODULE
    # ========================================================================
    def open_backup(self):
        if self.role != 'Admin':
            messagebox.showerror("Access Denied", "Only Administrators can create backups!")
            return
        
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#1a1a2e')
        container.pack(expand=True, fill='both')
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 relief='flat', cursor='hand2', padx=20, pady=5).pack(anchor='w', padx=20, pady=20)
        
        tk.Label(container, text="💾 Database Backup", font=('Arial', 24, 'bold'),
                bg='#1a1a2e', fg='white').pack(pady=30)
        
        tk.Label(container, text="Create a backup of the entire database", 
                font=('Arial', 12), bg='#1a1a2e', fg='#aaa').pack(pady=10)
        
        tk.Button(container, text="Create Backup", font=('Arial', 14, 'bold'),
                 bg='#27ae60', fg='white', width=25, height=2,
                 cursor='hand2', command=self.create_backup).pack(pady=20)
        
        tk.Label(container, text="⚠️ Note: mysqldump must be in system PATH", 
                font=('Arial', 10), bg='#1a1a2e', fg='#888').pack(pady=5)
        
        tk.Label(container, text="Windows: Add MySQL bin folder to PATH\nLinux/Mac: mysqldump usually available by default", 
                font=('Arial', 9), bg='#1a1a2e', fg='#666', justify='center').pack(pady=10)
    
    def create_backup(self):
        backup_dir = filedialog.askdirectory(title="Select Backup Location")
        if not backup_dir:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_dir, f"financial_backup_{timestamp}.sql")
            
            dump_cmd = f'mysqldump -h {DB_CONFIG["host"]} -u {DB_CONFIG["user"]} -p{DB_CONFIG["password"]} {DB_CONFIG["database"]} > "{backup_file}"'
            result = os.system(dump_cmd)
            
            if result == 0:
                query = "INSERT INTO backup_log (backup_file, performed_by, status) VALUES (%s, %s, %s)"
                DatabaseManager.execute_query(query, (backup_file, self.username, 'Success'))
                messagebox.showinfo("Success", f"Backup created successfully!\n\n{backup_file}")
            else:
                messagebox.showerror("Error", "Backup failed!\n\nEnsure mysqldump is installed and in PATH.")
        except Exception as e:
            messagebox.showerror("Error", f"Backup error: {e}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == "__main__":
    try:
        LoginWindow()
    except Exception as e:
        messagebox.showerror("Critical Error", f"Application failed to start:\n{e}")
        import traceback
        traceback.print_exc()