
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
        self.root.geometry("450x550")
        self.root.configure(bg='#1a1a2e')
        self.root.resizable(False, False)
        
        self.center_window()
        self.logged_in_user = None
        self.user_role = None
        self.linked_id = None
        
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
        
        info_text = "Default Logins:\nAdmin: admin/admin123\nEmployee: john/pass123\nStudent: jane/pass123"
        tk.Label(login_frame, text=info_text, 
                 font=('Arial', 9, 'italic'), bg='#1a1a2e', fg='#888', justify='left').pack(pady=(20, 0))
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter credentials!")
            return
        
        query = "SELECT username, full_name, role, linked_id FROM users WHERE username = %s AND password = %s"
        result = DatabaseManager.execute_query(query, (username, password), fetch=True)
        
        if result:
            self.logged_in_user = result[0][0]
            user_name = result[0][1]
            self.user_role = result[0][2]
            self.linked_id = result[0][3]
            
            messagebox.showinfo("Success", f"Welcome, {user_name}!")
            self.root.destroy()
            
            main_root = tk.Tk()
            if self.user_role == 'Admin':
                FinancialManagementSystem(main_root, self.logged_in_user, self.user_role, self.linked_id)
            elif self.user_role == 'Employee':
                EmployeePortal(main_root, self.logged_in_user, self.linked_id)
            elif self.user_role == 'Student':
                StudentPortal(main_root, self.logged_in_user, self.linked_id)
            
            main_root.mainloop()
        else:
            messagebox.showerror("Failed", "Invalid credentials!")
            self.password_entry.delete(0, tk.END)

# ============================================================================
# EMPLOYEE PORTAL
# ============================================================================
class EmployeePortal:
    def __init__(self, root, username, emp_id):
        self.root = root
        self.username = username
        self.emp_id = emp_id
        self.root.title(f"Employee Portal - {username}")
        self.root.geometry("1200x700")
        try:
            self.root.state('zoomed')
        except:
            pass
        self.root.configure(bg='#1a1a2e')
        
        emp_info = DatabaseManager.execute_query(
            "SELECT name, designation, department FROM employees WHERE emp_id = %s",
            (self.emp_id,), fetch=True
        )
        self.emp_name = emp_info[0][0] if emp_info else "Unknown"
        self.designation = emp_info[0][1] if emp_info else ""
        
        self.create_header()
        self.show_dashboard()
    
    def create_header(self):
        header = tk.Frame(self.root, bg='#16213e', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg='#16213e')
        title_frame.pack(side='left', padx=30)
        
        tk.Label(title_frame, text="💼", font=('Arial', 28),
                 bg='#16213e', fg='#e94560').pack(side='left', padx=(0, 10))
        tk.Label(title_frame, text="Employee Portal",
                 font=('Arial', 22, 'bold'), bg='#16213e', fg='white').pack(side='left')
        
        user_frame = tk.Frame(header, bg='#16213e')
        user_frame.pack(side='right', padx=30)
        
        tk.Label(user_frame, text=f"👤 {self.emp_name}",
                 font=('Arial', 11, 'bold'), bg='#16213e', fg='#e94560').pack(side='left', padx=10)
        tk.Label(user_frame, text=f"• {self.designation}",
                 font=('Arial', 10), bg='#16213e', fg='#aaa').pack(side='left', padx=5)
        
        tk.Button(user_frame, text="Logout", bg='#e94560', fg='white',
                  font=('Arial', 10, 'bold'), relief='flat',
                  cursor='hand2', command=self.logout, padx=20, pady=5).pack(side='left', padx=(20, 0))
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure?"):
            self.root.destroy()
            LoginWindow()
    
    def clear_content(self):
        for widget in self.root.winfo_children():
            if widget != self.root.winfo_children()[0]:
                widget.destroy()
    
    def show_dashboard(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Label(container, text="📊 My Dashboard", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        menu_frame = tk.Frame(container, bg='#ecf0f1')
        menu_frame.pack(expand=True)
        
        buttons = [
            ("💰 My Payroll", '#3498db', self.view_payroll),
            ("👤 My Profile", '#27ae60', self.view_profile),
            ("📄 Download Payslips", '#f39c12', self.download_payslips),
        ]
        
        for text, color, command in buttons:
            tk.Button(menu_frame, text=text, font=('Arial', 14, 'bold'),
                      bg=color, fg='white', width=30, height=2,
                      cursor='hand2', relief='flat', command=command).pack(pady=12)
    
    def view_profile(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.show_dashboard,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="👤 My Profile", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        query = "SELECT * FROM employees WHERE emp_id = %s"
        result = DatabaseManager.execute_query(query, (self.emp_id,), fetch=True)
        
        if result:
            emp = result[0]
            profile_frame = tk.Frame(container, bg='white', relief='raised', bd=2)
            profile_frame.pack(padx=50, pady=20, fill='both', expand=True)
            
            details = [
                ("Employee ID", emp[0]),
                ("Name", emp[1]),
                ("Designation", emp[2]),
                ("Department", emp[3]),
                ("Base Salary", f"₹{emp[4]:,.2f}"),
                ("Joined Date", emp[5]),
                ("Email", emp[6]),
                ("Phone", emp[7]),
                ("Status", emp[8]),
            ]
            
            for i, (label, value) in enumerate(details):
                tk.Label(profile_frame, text=f"{label}:", font=('Arial', 12, 'bold'),
                         bg='white', anchor='w').grid(row=i, column=0, sticky='w', padx=50, pady=10)
                tk.Label(profile_frame, text=str(value), font=('Arial', 12),
                         bg='white', anchor='w').grid(row=i, column=1, sticky='w', padx=20, pady=10)
    
    def view_payroll(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.show_dashboard,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="💰 My Payroll History", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        list_frame = tk.Frame(container, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Month', 'Year', 'Base Salary', 'Allowances', 'Deductions', 'Net Salary', 'Payment Date')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        query = "SELECT payroll_id, month, year, base_salary, allowances, deductions, net_salary, payment_date FROM payroll WHERE emp_id = %s ORDER BY year DESC, month DESC"
        results = DatabaseManager.execute_query(query, (self.emp_id,), fetch=True)
        
        if results:
            for row in results:
                tree.insert('', 'end', values=row)
        else:
            tk.Label(list_frame, text="No payroll records found", font=('Arial', 14),
                     bg='white', fg='#888').pack(pady=50)
    
    def download_payslips(self):
        query = "SELECT * FROM payroll WHERE emp_id = %s ORDER BY year DESC, month DESC"
        results = DatabaseManager.execute_query(query, (self.emp_id,), fetch=True)
        
        if not results:
            messagebox.showinfo("Payslips", "No payroll records found!")
            return
        
        df = pd.DataFrame(results, columns=['ID', 'Emp ID', 'Month', 'Year', 'Base Salary',
                                              'Allowances', 'Deductions', 'Net Salary', 
                                              'Payment Date', 'Created By', 'Created At'])
        
        file_path = f"payslips_{self.emp_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        df.to_excel(file_path, index=False)
        
        full_path = os.path.abspath(file_path)
        messagebox.showinfo("Success", f"Payslips downloaded!\n\nLocation:\n{full_path}")

# ============================================================================
# STUDENT PORTAL
# ============================================================================
class StudentPortal:
    def __init__(self, root, username, student_id):
        self.root = root
        self.username = username
        self.student_id = student_id
        self.root.title(f"Student Portal - {username}")
        self.root.geometry("1200x700")
        try:
            self.root.state('zoomed')
        except:
            pass
        self.root.configure(bg='#1a1a2e')
        
        student_info = DatabaseManager.execute_query(
            "SELECT name, roll_number, course FROM students WHERE student_id = %s",
            (self.student_id,), fetch=True
        )
        self.student_name = student_info[0][0] if student_info else "Unknown"
        self.roll_number = student_info[0][1] if student_info else ""
        
        self.create_header()
        self.show_dashboard()
    
    def create_header(self):
        header = tk.Frame(self.root, bg='#16213e', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg='#16213e')
        title_frame.pack(side='left', padx=30)
        
        tk.Label(title_frame, text="🎓", font=('Arial', 28),
                 bg='#16213e', fg='#e94560').pack(side='left', padx=(0, 10))
        tk.Label(title_frame, text="Student Portal",
                 font=('Arial', 22, 'bold'), bg='#16213e', fg='white').pack(side='left')
        
        user_frame = tk.Frame(header, bg='#16213e')
        user_frame.pack(side='right', padx=30)
        
        tk.Label(user_frame, text=f"👤 {self.student_name}",
                 font=('Arial', 11, 'bold'), bg='#16213e', fg='#e94560').pack(side='left', padx=10)
        tk.Label(user_frame, text=f"• {self.roll_number}",
                 font=('Arial', 10), bg='#16213e', fg='#aaa').pack(side='left', padx=5)
        
        tk.Button(user_frame, text="Logout", bg='#e94560', fg='white',
                  font=('Arial', 10, 'bold'), relief='flat',
                  cursor='hand2', command=self.logout, padx=20, pady=5).pack(side='left', padx=(20, 0))
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure?"):
            self.root.destroy()
            LoginWindow()
    
    def clear_content(self):
        for widget in self.root.winfo_children():
            if widget != self.root.winfo_children()[0]:
                widget.destroy()
    
    def show_dashboard(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Label(container, text="📊 My Dashboard", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        stats_frame = tk.Frame(container, bg='#ecf0f1')
        stats_frame.pack(fill='x', padx=50, pady=20)
        
        total_expenses = DatabaseManager.execute_query(
            "SELECT SUM(amount) FROM expenses WHERE student_id = %s",
            (self.student_id,), fetch=True
        )
        pending_expenses = DatabaseManager.execute_query(
            "SELECT SUM(amount) FROM expenses WHERE student_id = %s AND payment_status = 'Pending'",
            (self.student_id,), fetch=True
        )
        paid_expenses = DatabaseManager.execute_query(
            "SELECT SUM(amount) FROM expenses WHERE student_id = %s AND payment_status = 'Paid'",
            (self.student_id,), fetch=True
        )
        
        stats = [
            ("Total Expenses", f"₹{total_expenses[0][0] if total_expenses[0][0] else 0:,.2f}", '#3498db'),
            ("Pending Payments", f"₹{pending_expenses[0][0] if pending_expenses[0][0] else 0:,.2f}", '#e74c3c'),
            ("Paid", f"₹{paid_expenses[0][0] if paid_expenses[0][0] else 0:,.2f}", '#27ae60'),
        ]
        
        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=2,
                            highlightbackground=color, highlightthickness=3)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='ew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=('Arial', 12),
                     bg='white', fg='#555').pack(pady=(15, 5))
            tk.Label(card, text=str(value), font=('Arial', 20, 'bold'),
                     bg='white', fg=color).pack(pady=(5, 15), padx=30)
        
        menu_frame = tk.Frame(container, bg='#ecf0f1')
        menu_frame.pack(expand=True, pady=20)
        
        buttons = [
            ("💸 My Expenses", '#e74c3c', self.view_expenses),
            ("👤 My Profile", '#3498db', self.view_profile),
            ("📄 Download Statement", '#f39c12', self.download_statement),
        ]
        
        for text, color, command in buttons:
            tk.Button(menu_frame, text=text, font=('Arial', 14, 'bold'),
                      bg=color, fg='white', width=30, height=2,
                      cursor='hand2', relief='flat', command=command).pack(pady=12)
    
    def view_profile(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.show_dashboard,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="👤 My Profile", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        query = "SELECT * FROM students WHERE student_id = %s"
        result = DatabaseManager.execute_query(query, (self.student_id,), fetch=True)
        
        if result:
            student = result[0]
            profile_frame = tk.Frame(container, bg='white', relief='raised', bd=2)
            profile_frame.pack(padx=50, pady=20, fill='both', expand=True)
            
            details = [
                ("Student ID", student[0]),
                ("Name", student[1]),
                ("Roll Number", student[2]),
                ("Course", student[3]),
                ("Semester", student[4]),
                ("Admission Date", student[5]),
                ("Email", student[6]),
                ("Phone", student[7]),
                ("Status", student[8]),
            ]
            
            for i, (label, value) in enumerate(details):
                tk.Label(profile_frame, text=f"{label}:", font=('Arial', 12, 'bold'),
                         bg='white', anchor='w').grid(row=i, column=0, sticky='w', padx=50, pady=10)
                tk.Label(profile_frame, text=str(value), font=('Arial', 12),
                         bg='white', anchor='w').grid(row=i, column=1, sticky='w', padx=20, pady=10)
    
    def view_expenses(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.show_dashboard,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="💸 My Expenses", font=('Arial', 24, 'bold'),
                 bg='#ecf0f1').pack(pady=20)
        
        filter_frame = tk.Frame(container, bg='#ecf0f1')
        filter_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(filter_frame, text="Filter by Status:", bg='#ecf0f1', 
                 font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        self.expense_filter = ttk.Combobox(filter_frame, 
                                           values=['All', 'Pending', 'Paid', 'Cancelled'],
                                           width=15, font=('Arial', 10))
        self.expense_filter.set('All')
        self.expense_filter.pack(side='left', padx=5)
        tk.Button(filter_frame, text="Apply Filter", bg='#3498db', fg='white',
                  command=self.filter_student_expenses).pack(side='left', padx=5)
        
        list_frame = tk.Frame(container, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ('ID', 'Type', 'Amount', 'Description', 'Date', 'Status')
        self.expense_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.expense_tree.heading(col, text=col)
            if col == 'Description':
                self.expense_tree.column(col, width=250)
            else:
                self.expense_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.expense_tree.yview)
        self.expense_tree.configure(yscrollcommand=scrollbar.set)
        
        self.expense_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_student_expenses()
    
    def filter_student_expenses(self):
        status = self.expense_filter.get()
        
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        if status == 'All':
            query = """SELECT expense_id, expense_type, amount, description, 
                       expense_date, payment_status FROM expenses 
                       WHERE student_id = %s ORDER BY expense_date DESC"""
            results = DatabaseManager.execute_query(query, (self.student_id,), fetch=True)
        else:
            query = """SELECT expense_id, expense_type, amount, description, 
                       expense_date, payment_status FROM expenses 
                       WHERE student_id = %s AND payment_status = %s 
                       ORDER BY expense_date DESC"""
            results = DatabaseManager.execute_query(query, (self.student_id, status), fetch=True)
        
        if results:
            for row in results:
                self.expense_tree.insert('', 'end', values=row)
    
    def load_student_expenses(self):
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        query = """SELECT expense_id, expense_type, amount, description, 
                   expense_date, payment_status FROM expenses 
                   WHERE student_id = %s ORDER BY expense_date DESC"""
        results = DatabaseManager.execute_query(query, (self.student_id,), fetch=True)
        
        if results:
            for row in results:
                self.expense_tree.insert('', 'end', values=row)
    
    def download_statement(self):
        query = """SELECT expense_id, expense_type, amount, description, 
                   expense_date, payment_status, created_at 
                   FROM expenses WHERE student_id = %s ORDER BY expense_date DESC"""
        results = DatabaseManager.execute_query(query, (self.student_id,), fetch=True)
        
        if not results:
            messagebox.showinfo("Statement", "No expense records found!")
            return
        
        df = pd.DataFrame(results, columns=['ID', 'Type', 'Amount', 'Description',
                                           'Date', 'Status', 'Created At'])
        
        file_path = f"statement_{self.student_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        df.to_excel(file_path, index=False)
        
        full_path = os.path.abspath(file_path)
        messagebox.showinfo("Success", f"Statement downloaded!\n\nLocation:\n{full_path}")

# ============================================================================
# ADMIN SYSTEM - MAIN APPLICATION
# ============================================================================
class FinancialManagementSystem:
    def __init__(self, root, username, role, linked_id):
        self.root = root
        self.username = username
        self.role = role
        self.linked_id = linked_id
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
        
        tk.Label(user_frame, text=f"👤 {self.username}",
                 font=('Arial', 11, 'bold'), bg='#16213e', fg='#e94560').pack(side='left', padx=10)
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
        
        tk.Label(menu_container, text="Admin Control Panel", 
                 font=('Arial', 28, 'bold'), bg='#1a1a2e', fg='white').pack(pady=(50, 40))
        
        buttons_frame = tk.Frame(menu_container, bg='#1a1a2e')
        buttons_frame.pack(expand=True)
        
        buttons = [
            ("📊 Dashboard", '#9b59b6', self.open_dashboard),
            ("💼 Payroll Management", '#3498db', self.open_payroll_module),
            ("🎓 Student Expenses", '#e74c3c', self.open_expense_module),
            ("👥 User Management", '#1abc9c', self.open_user_management),
            ("📈 Reports", '#f39c12', self.open_reports),
            ("💾 Backup & Restore", '#34495e', self.open_backup),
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
    # DASHBOARD MODULE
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
        
        stats_frame = tk.Frame(container, bg='#ecf0f1')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        emp_count = DatabaseManager.execute_query("SELECT COUNT(*) FROM employees WHERE status='Active'", fetch=True)
        student_count = DatabaseManager.execute_query("SELECT COUNT(*) FROM students WHERE status='Active'", fetch=True)
        total_payroll = DatabaseManager.execute_query("SELECT SUM(net_salary) FROM payroll WHERE year=YEAR(CURDATE())", fetch=True)
        pending = DatabaseManager.execute_query("SELECT SUM(amount) FROM expenses WHERE payment_status='Pending'", fetch=True)
        
        stats = [
            ("Total Employees", emp_count[0][0] if emp_count else 0, '#3498db'),
            ("Active Students", student_count[0][0] if student_count else 0, '#e74c3c'),
            ("Annual Payroll", f"₹{total_payroll[0][0]:,.0f}" if total_payroll and total_payroll[0][0] else "₹0", '#27ae60'),
            ("Pending Expenses", f"₹{pending[0][0]:,.0f}" if pending and pending[0][0] else "₹0", '#f39c12'),
        ]
        
        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=2,
                            highlightbackground=color, highlightthickness=3)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='ew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=('Arial', 12),
                     bg='white', fg='#555').pack(pady=(15, 5))
            tk.Label(card, text=str(value), font=('Arial', 24, 'bold'),
                     bg='white', fg=color).pack(pady=(5, 15), padx=30)
        
        # Charts
        chart_frame = tk.Frame(container, bg='#ecf0f1')
        chart_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        self.create_dashboard_charts(chart_frame)
    
    def create_dashboard_charts(self, parent):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        fig.patch.set_facecolor('#ecf0f1')
        
        # Payroll by department
        query = """SELECT e.department, SUM(p.net_salary) as total 
                   FROM payroll p JOIN employees e ON p.emp_id = e.emp_id 
                   GROUP BY e.department"""
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if results:
            depts = [r[0] for r in results]
            amounts = [float(r[1]) for r in results]
            ax1.bar(depts, amounts, color='#3498db')
            ax1.set_title('Payroll by Department', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Amount (₹)')
            ax1.tick_params(axis='x', rotation=45)
        
        # Expense status
        query = """SELECT payment_status, COUNT(*) FROM expenses GROUP BY payment_status"""
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if results:
            statuses = [r[0] for r in results]
            counts = [r[1] for r in results]
            colors_pie = ['#e74c3c', '#27ae60', '#95a5a6'] # Pending, Paid, Cancelled
            ax2.pie(counts, labels=statuses, autopct='%1.1f%%', colors=colors_pie[:len(counts)])
            ax2.set_title('Expense Payment Status', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    # ========================================================================
    # USER MANAGEMENT MODULE
    # ========================================================================
    def open_user_management(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="👥 User Management", font=('Arial', 20, 'bold'),
                 bg='#ecf0f1').pack(pady=10)
        
        input_frame = tk.LabelFrame(container, text="Create New User Login", 
                                    font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(input_frame, text="Username:", bg='white', font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5, padx=5)
        self.new_username = tk.Entry(input_frame, width=25, font=('Arial', 10))
        self.new_username.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Password:", bg='white', font=('Arial', 10)).grid(row=0, column=2, sticky='w', pady=5, padx=5)
        self.new_password = tk.Entry(input_frame, width=25, font=('Arial', 10), show='*')
        self.new_password.grid(row=0, column=3, padx=10, pady=5)
        
        tk.Label(input_frame, text="Full Name:", bg='white', font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5, padx=5)
        self.new_fullname = tk.Entry(input_frame, width=25, font=('Arial', 10))
        self.new_fullname.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Role:", bg='white', font=('Arial', 10)).grid(row=1, column=2, sticky='w', pady=5, padx=5)
        self.new_role = ttk.Combobox(input_frame, values=['Admin', 'Employee', 'Student'], width=23, font=('Arial', 10))
        self.new_role.grid(row=1, column=3, padx=10, pady=5)
        self.new_role.bind('<<ComboboxSelected>>', self.on_role_change)
        
        tk.Label(input_frame, text="Link to ID:", bg='white', font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5, padx=5)
        self.new_linked_id = tk.Entry(input_frame, width=25, font=('Arial', 10))
        self.new_linked_id.grid(row=2, column=1, padx=10, pady=5)
        self.link_label = tk.Label(input_frame, text="(Leave empty for Admin)", bg='white', font=('Arial', 9, 'italic'), fg='#888')
        self.link_label.grid(row=2, column=2, columnspan=2, sticky='w', padx=5)
        
        tk.Button(input_frame, text="Create User", bg='#27ae60', fg='white',
                  command=self.create_user).grid(row=3, column=0, columnspan=4, pady=15)
        
        list_frame = tk.Frame(container, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        tk.Label(list_frame, text="Existing Users", font=('Arial', 14, 'bold'),
                 bg='white').pack(pady=10)
        
        columns = ('ID', 'Username', 'Full Name', 'Role', 'Linked ID', 'Created At')
        self.user_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scrollbar.set)
        
        self.user_tree.pack(side='left', fill='both', expand=True, padx=10)
        scrollbar.pack(side='right', fill='y')
        
        btn_frame = tk.Frame(list_frame, bg='white')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Refresh", bg='#3498db', fg='white',
                  command=self.load_users).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Delete Selected", bg='#e74c3c', fg='white',
                  command=self.delete_user).pack(side='left', padx=5)
        
        self.load_users()
    
    def on_role_change(self, event=None):
        role = self.new_role.get()
        if role == 'Employee':
            self.link_label.config(text="(Enter Employee ID)")
        elif role == 'Student':
            self.link_label.config(text="(Enter Student ID)")
        else:
            self.link_label.config(text="(Leave empty for Admin)")
    
    def create_user(self):
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        fullname = self.new_fullname.get().strip()
        role = self.new_role.get()
        linked_id = self.new_linked_id.get().strip()
        
        if not all([username, password, fullname, role]):
            messagebox.showwarning("Error", "Fill all required fields!")
            return
        
        if role in ['Employee', 'Student'] and not linked_id:
            messagebox.showwarning("Error", f"{role} must have a linked ID!")
            return
        
        check = DatabaseManager.execute_query(
            "SELECT username FROM users WHERE username = %s",
            (username,), fetch=True
        )
        if check:
            messagebox.showerror("Error", "Username already exists!")
            return
        
        if role == 'Employee' and linked_id:
            check_emp = DatabaseManager.execute_query(
                "SELECT emp_id FROM employees WHERE emp_id = %s",
                (int(linked_id),), fetch=True
            )
            if not check_emp:
                messagebox.showerror("Error", "Employee ID not found!")
                return
        elif role == 'Student' and linked_id:
            check_stu = DatabaseManager.execute_query(
                "SELECT student_id FROM students WHERE student_id = %s",
                (int(linked_id),), fetch=True
            )
            if not check_stu:
                messagebox.showerror("Error", "Student ID not found!")
                return
        
        query = """INSERT INTO users (username, password, full_name, role, linked_id)
                   VALUES (%s, %s, %s, %s, %s)"""
        
        link_val = int(linked_id) if linked_id else None
        
        if DatabaseManager.execute_query(query, (username, password, fullname, role, link_val)):
            messagebox.showinfo("Success", f"User '{username}' created successfully!")
            self.new_username.delete(0, tk.END)
            self.new_password.delete(0, tk.END)
            self.new_fullname.delete(0, tk.END)
            self.new_role.set('')
            self.new_linked_id.delete(0, tk.END)
            self.load_users()
    
    def load_users(self):
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT * FROM users ORDER BY user_id DESC", fetch=True)
        if results:
            for row in results:
                display_row = (row[0], row[1], row[3], row[4], row[5] if row[5] else 'N/A', row[6])
                self.user_tree.insert('', 'end', values=display_row)
    
    def delete_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a user to delete!")
            return
        
        item = self.user_tree.item(selected[0])
        user_id = item['values'][0]
        username = item['values'][1]
        
        if username == 'admin':
            messagebox.showerror("Error", "Cannot delete admin user!")
            return
        
        if messagebox.askyesno("Confirm", f"Delete user '{username}'?"):
            query = "DELETE FROM users WHERE user_id = %s"
            if DatabaseManager.execute_query(query, (user_id,)):
                messagebox.showinfo("Success", "User deleted!")
                self.load_users()
    
    # ========================================================================
    # PAYROLL MODULE
    # ========================================================================
    def open_payroll_module(self):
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
        
        # Employee Management Tab
        emp_frame = tk.Frame(notebook, bg='white')
        notebook.add(emp_frame, text='Employee Management')
        self.create_employee_management(emp_frame)
        
        # Payroll Processing Tab
        payroll_frame = tk.Frame(notebook, bg='white')
        notebook.add(payroll_frame, text='Payroll Processing')
        self.create_payroll_processing(payroll_frame)
    
    def create_employee_management(self, parent):
        input_frame = tk.LabelFrame(parent, text="Add New Employee", 
                                    font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        labels = ['Name:', 'Designation:', 'Department:', 'Base Salary:', 'Joined Date (YYYY-MM-DD):', 'Email:', 'Phone:']
        self.emp_entries = {}
        
        for i, label in enumerate(labels):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=label, bg='white', font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            entry = tk.Entry(input_frame, width=25, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.emp_entries[label] = entry
        
        btn_frame = tk.Frame(input_frame, bg='white')
        btn_frame.grid(row=4, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="Add Employee", bg='#27ae60', fg='white',
                  command=self.add_employee).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Clear Fields", bg='#95a5a6', fg='white',
                  command=lambda: self.clear_entries(self.emp_entries)).pack(side='left', padx=5)
        
        list_frame = tk.Frame(parent, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Name', 'Designation', 'Department', 'Salary', 'Joined', 'Status')
        self.emp_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.emp_tree.heading(col, text=col)
            self.emp_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.emp_tree.yview)
        self.emp_tree.configure(yscrollcommand=scrollbar.set)
        
        self.emp_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        btn_frame2 = tk.Frame(list_frame, bg='white')
        btn_frame2.pack(pady=10)
        
        tk.Button(btn_frame2, text="Refresh", bg='#3498db', fg='white',
                  command=self.load_employees).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Update Status", bg='#f39c12', fg='white',
                  command=self.update_employee_status).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Delete", bg='#e74c3c', fg='white',
                  command=self.delete_employee).pack(side='left', padx=5)
        
        self.load_employees()
    
    def add_employee(self):
        try:
            name = self.emp_entries['Name:'].get().strip()
            designation = self.emp_entries['Designation:'].get().strip()
            department = self.emp_entries['Department:'].get().strip()
            salary = float(self.emp_entries['Base Salary:'].get().strip())
            joined = self.emp_entries['Joined Date (YYYY-MM-DD):'].get().strip()
            email = self.emp_entries['Email:'].get().strip()
            phone = self.emp_entries['Phone:'].get().strip()
            
            if not all([name, designation, department, salary, joined]):
                messagebox.showwarning("Error", "Fill all required fields!")
                return
            
            query = """INSERT INTO employees (name, designation, department, base_salary, 
                       joined_date, email, phone) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (name, designation, department, salary, joined, email, phone)):
                messagebox.showinfo("Success", "Employee added successfully!")
                self.clear_entries(self.emp_entries)
                self.load_employees()
        except ValueError:
            messagebox.showerror("Error", "Invalid salary amount!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add employee: {e}")
    
    def load_employees(self):
        for item in self.emp_tree.get_children():
            self.emp_tree.delete(item)
        
        results = DatabaseManager.execute_query(
            "SELECT emp_id, name, designation, department, base_salary, joined_date, status FROM employees ORDER BY emp_id DESC", 
            fetch=True
        )
        if results:
            for row in results:
                self.emp_tree.insert('', 'end', values=row)
    
    def update_employee_status(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an employee!")
            return
        
        item = self.emp_tree.item(selected[0])
        emp_id = item['values'][0]
        current_status = item['values'][6]
        new_status = 'Inactive' if current_status == 'Active' else 'Active'
        
        query = "UPDATE employees SET status = %s WHERE emp_id = %s"
        if DatabaseManager.execute_query(query, (new_status, emp_id)):
            messagebox.showinfo("Success", f"Status updated to {new_status}")
            self.load_employees()
    
    def delete_employee(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an employee!")
            return
        
        item = self.emp_tree.item(selected[0])
        emp_id = item['values'][0]
        emp_name = item['values'][1]
        
        if messagebox.askyesno("Confirm", f"Delete employee '{emp_name}'?\nThis will also delete their payroll records!"):
            # ON DELETE CASCADE in SQL will handle payroll deletion
            query = "DELETE FROM employees WHERE emp_id = %s"
            if DatabaseManager.execute_query(query, (emp_id,)):
                messagebox.showinfo("Success", "Employee deleted!")
                self.load_employees()
    
    def create_payroll_processing(self, parent):
        input_frame = tk.LabelFrame(parent, text="Generate Payroll", 
                                    font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(input_frame, text="Select Employee:", bg='white', font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5, padx=5)
        self.payroll_emp = ttk.Combobox(input_frame, width=30, font=('Arial', 10), state='readonly')
        self.payroll_emp.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Month:", bg='white', font=('Arial', 10)).grid(row=0, column=2, sticky='w', pady=5, padx=5)
        months = ['January', 'February', 'March', 'April', 'May', 'June', 
                  'July', 'August', 'September', 'October', 'November', 'December']
        self.payroll_month = ttk.Combobox(input_frame, values=months, width=15, font=('Arial', 10))
        self.payroll_month.grid(row=0, column=3, padx=10, pady=5)
        self.payroll_month.set(datetime.now().strftime('%B'))
        
        tk.Label(input_frame, text="Year:", bg='white', font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5, padx=5)
        self.payroll_year = tk.Entry(input_frame, width=15, font=('Arial', 10))
        self.payroll_year.insert(0, str(datetime.now().year))
        self.payroll_year.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Allowances:", bg='white', font=('Arial', 10)).grid(row=1, column=2, sticky='w', pady=5, padx=5)
        self.payroll_allowances = tk.Entry(input_frame, width=15, font=('Arial', 10))
        self.payroll_allowances.insert(0, '0')
        self.payroll_allowances.grid(row=1, column=3, padx=10, pady=5)
        
        tk.Label(input_frame, text="Deductions:", bg='white', font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5, padx=5)
        self.payroll_deductions = tk.Entry(input_frame, width=15, font=('Arial', 10))
        self.payroll_deductions.insert(0, '0')
        self.payroll_deductions.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Payment Date (YYYY-MM-DD):", bg='white', font=('Arial', 10)).grid(row=2, column=2, sticky='w', pady=5, padx=5)
        self.payroll_date = tk.Entry(input_frame, width=15, font=('Arial', 10))
        self.payroll_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.payroll_date.grid(row=2, column=3, padx=10, pady=5)
        
        btn_frame = tk.Frame(input_frame, bg='white')
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="Load Employees", bg='#3498db', fg='white',
                  command=self.load_payroll_employees).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Generate Payroll", bg='#27ae60', fg='white',
                  command=self.generate_payroll).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Clear", bg='#95a5a6', fg='white',
                  command=self.clear_payroll_form).pack(side='left', padx=5)
        
        list_frame = tk.Frame(parent, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        tk.Label(list_frame, text="Payroll Records", font=('Arial', 14, 'bold'),
                 bg='white').pack(pady=10)
        
        columns = ('ID', 'Employee', 'Month', 'Year', 'Base', 'Allowances', 'Deductions', 'Net Salary', 'Date')
        self.payroll_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.payroll_tree.heading(col, text=col)
            self.payroll_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.payroll_tree.yview)
        self.payroll_tree.configure(yscrollcommand=scrollbar.set)
        
        self.payroll_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        btn_frame2 = tk.Frame(list_frame, bg='white')
        btn_frame2.pack(pady=10)
        
        tk.Button(btn_frame2, text="Refresh", bg='#3498db', fg='white',
                  command=self.load_payroll_records).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Delete", bg='#e74c3c', fg='white',
                  command=self.delete_payroll).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Export to Excel", bg='#27ae60', fg='white',
                  command=self.export_payroll).pack(side='left', padx=5)
        
        self.load_payroll_employees()
        self.load_payroll_records()
    
    def load_payroll_employees(self):
        results = DatabaseManager.execute_query(
            "SELECT emp_id, name FROM employees WHERE status='Active' ORDER BY name", 
            fetch=True
        )
        if results:
            emp_list = [f"{row[0]} - {row[1]}" for row in results]
            self.payroll_emp['values'] = emp_list
    
    def clear_payroll_form(self):
        self.payroll_allowances.delete(0, tk.END)
        self.payroll_allowances.insert(0, '0')
        self.payroll_deductions.delete(0, tk.END)
        self.payroll_deductions.insert(0, '0')
    
    def generate_payroll(self):
        try:
            emp_data = self.payroll_emp.get()
            if not emp_data:
                messagebox.showwarning("Error", "Select an employee!")
                return
            
            emp_id = int(emp_data.split(' - ')[0])
            month = self.payroll_month.get()
            year = int(self.payroll_year.get())
            allowances = float(self.payroll_allowances.get())
            deductions = float(self.payroll_deductions.get())
            payment_date = self.payroll_date.get()
            
            # Check if payroll already exists
            check = DatabaseManager.execute_query(
                "SELECT * FROM payroll WHERE emp_id = %s AND month = %s AND year = %s",
                (emp_id, month, year), fetch=True
            )
            if check:
                messagebox.showwarning("Duplicate", "Payroll for this month already exists!")
                return
            
            # Get base salary
            salary_result = DatabaseManager.execute_query(
                "SELECT base_salary FROM employees WHERE emp_id = %s",
                (emp_id,), fetch=True
            )
            base_salary = float(salary_result[0][0])
            
            net_salary = base_salary + allowances - deductions
            
            query = """INSERT INTO payroll (emp_id, month, year, base_salary, allowances, 
                       deductions, net_salary, payment_date, created_by) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (emp_id, month, year, base_salary, 
                                                    allowances, deductions, net_salary, 
                                                    payment_date, self.username)):
                messagebox.showinfo("Success", f"Payroll generated!\nNet Salary: ₹{net_salary:,.2f}")
                self.clear_payroll_form()
                self.load_payroll_records()
        except ValueError as e:
            messagebox.showerror("Error", "Invalid numeric values!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")
    
    def load_payroll_records(self):
        for item in self.payroll_tree.get_children():
            self.payroll_tree.delete(item)
        
        query = """SELECT p.payroll_id, e.name, p.month, p.year, p.base_salary, 
                   p.allowances, p.deductions, p.net_salary, p.payment_date 
                   FROM payroll p JOIN employees e ON p.emp_id = e.emp_id 
                   ORDER BY p.year DESC, p.month DESC"""
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if results:
            for row in results:
                self.payroll_tree.insert('', 'end', values=row)
    
    def delete_payroll(self):
        selected = self.payroll_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a payroll record!")
            return
        
        item = self.payroll_tree.item(selected[0])
        payroll_id = item['values'][0]
        
        if messagebox.askyesno("Confirm", "Delete this payroll record?"):
            query = "DELETE FROM payroll WHERE payroll_id = %s"
            if DatabaseManager.execute_query(query, (payroll_id,)):
                messagebox.showinfo("Success", "Payroll deleted!")
                self.load_payroll_records()
    
    def export_payroll(self):
        results = DatabaseManager.execute_query(
            """SELECT p.payroll_id, e.name, p.month, p.year, p.base_salary, 
               p.allowances, p.deductions, p.net_salary, p.payment_date, p.created_by 
               FROM payroll p JOIN employees e ON p.emp_id = e.emp_id 
               ORDER BY p.year DESC, p.month DESC""",
            fetch=True
        )
        
        if not results:
            messagebox.showinfo("Export", "No payroll records to export!")
            return
        
        df = pd.DataFrame(results, columns=['ID', 'Employee', 'Month', 'Year', 'Base Salary',
                                              'Allowances', 'Deductions', 'Net Salary', 
                                              'Payment Date', 'Created By'])
        
        file_path = f"payroll_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False)
        
        messagebox.showinfo("Success", f"Exported to:\n{os.path.abspath(file_path)}")
    
    # ========================================================================
    # STUDENT EXPENSE MODULE
    # ========================================================================
    def open_expense_module(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
        
        tk.Label(container, text="🎓 Student Expense Management", font=('Arial', 20, 'bold'),
                 bg='#ecf0f1').pack(pady=10)
        
        notebook = ttk.Notebook(container)
        notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        student_frame = tk.Frame(notebook, bg='white')
        notebook.add(student_frame, text='Student Management')
        self.create_student_management(student_frame)
        
        expense_frame = tk.Frame(notebook, bg='white')
        notebook.add(expense_frame, text='Expense Management')
        self.create_expense_management(expense_frame)
    
    def create_student_management(self, parent):
        input_frame = tk.LabelFrame(parent, text="Add New Student", 
                                    font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        labels = ['Name:', 'Roll Number:', 'Course:', 'Semester:', 'Admission Date (YYYY-MM-DD):', 'Email:', 'Phone:']
        self.student_entries = {}
        
        for i, label in enumerate(labels):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(input_frame, text=label, bg='white', font=('Arial', 10)).grid(row=row, column=col, sticky='w', pady=5, padx=5)
            entry = tk.Entry(input_frame, width=25, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=10, pady=5)
            self.student_entries[label] = entry
        
        btn_frame = tk.Frame(input_frame, bg='white')
        btn_frame.grid(row=4, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="Add Student", bg='#27ae60', fg='white',
                  command=self.add_student).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Clear Fields", bg='#95a5a6', fg='white',
                  command=lambda: self.clear_entries(self.student_entries)).pack(side='left', padx=5)
        
        list_frame = tk.Frame(parent, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('ID', 'Name', 'Roll No', 'Course', 'Semester', 'Admission', 'Status')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        btn_frame2 = tk.Frame(list_frame, bg='white')
        btn_frame2.pack(pady=10)
        
        tk.Button(btn_frame2, text="Refresh", bg='#3498db', fg='white',
                  command=self.load_students).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Update Status", bg='#f39c12', fg='white',
                  command=self.update_student_status).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Delete", bg='#e74c3c', fg='white',
                  command=self.delete_student).pack(side='left', padx=5)
        
        self.load_students()
    
    def add_student(self):
        try:
            name = self.student_entries['Name:'].get().strip()
            roll = self.student_entries['Roll Number:'].get().strip()
            course = self.student_entries['Course:'].get().strip()
            semester = int(self.student_entries['Semester:'].get().strip())
            admission = self.student_entries['Admission Date (YYYY-MM-DD):'].get().strip()
            email = self.student_entries['Email:'].get().strip()
            phone = self.student_entries['Phone:'].get().strip()
            
            if not all([name, roll, course, semester, admission]):
                messagebox.showwarning("Error", "Fill all required fields!")
                return
            
            query = """INSERT INTO students (name, roll_number, course, semester, 
                       admission_date, email, phone) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (name, roll, course, semester, admission, email, phone)):
                messagebox.showinfo("Success", "Student added successfully!")
                self.clear_entries(self.student_entries)
                self.load_students()
        except ValueError:
            messagebox.showerror("Error", "Invalid semester number!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add student: {e}")
    
    def load_students(self):
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        results = DatabaseManager.execute_query(
            "SELECT student_id, name, roll_number, course, semester, admission_date, status FROM students ORDER BY student_id DESC", 
            fetch=True
        )
        if results:
            for row in results:
                self.student_tree.insert('', 'end', values=row)
    
    def update_student_status(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a student!")
            return
        
        item = self.student_tree.item(selected[0])
        student_id = item['values'][0]
        
        status_options = ['Active', 'Inactive', 'Graduated']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Update Status")
        dialog.geometry("300x150")
        dialog.configure(bg='white')
        
        tk.Label(dialog, text="Select New Status:", bg='white', font=('Arial', 12)).pack(pady=20)
        status_var = tk.StringVar()
        status_combo = ttk.Combobox(dialog, textvariable=status_var, values=status_options, width=20)
        status_combo.pack(pady=10)
        
        def update():
            new_status = status_var.get()
            if new_status:
                query = "UPDATE students SET status = %s WHERE student_id = %s"
                if DatabaseManager.execute_query(query, (new_status, student_id)):
                    messagebox.showinfo("Success", f"Status updated to {new_status}")
                    dialog.destroy()
                    self.load_students()
        
        tk.Button(dialog, text="Update", bg='#27ae60', fg='white', command=update).pack(pady=10)
    
    def delete_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a student!")
            return
        
        item = self.student_tree.item(selected[0])
        student_id = item['values'][0]
        student_name = item['values'][1]
        
        if messagebox.askyesno("Confirm", f"Delete student '{student_name}'?\nThis will also delete their expense records!"):
            # ON DELETE CASCADE handles expense deletion
            query = "DELETE FROM students WHERE student_id = %s"
            if DatabaseManager.execute_query(query, (student_id,)):
                messagebox.showinfo("Success", "Student deleted!")
                self.load_students()
    
    def create_expense_management(self, parent):
        input_frame = tk.LabelFrame(parent, text="Add New Expense", 
                                    font=('Arial', 12, 'bold'), bg='white', padx=20, pady=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(input_frame, text="Select Student:", bg='white', font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5, padx=5)
        self.expense_student = ttk.Combobox(input_frame, width=30, font=('Arial', 10), state='readonly')
        self.expense_student.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Expense Type:", bg='white', font=('Arial', 10)).grid(row=0, column=2, sticky='w', pady=5, padx=5)
        expense_types = ['Tuition Fee', 'Library Fee', 'Lab Fee', 'Hostel Fee', 'Transport', 'Books', 'Other']
        self.expense_type = ttk.Combobox(input_frame, values=expense_types, width=20, font=('Arial', 10))
        self.expense_type.grid(row=0, column=3, padx=10, pady=5)
        
        tk.Label(input_frame, text="Amount:", bg='white', font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5, padx=5)
        self.expense_amount = tk.Entry(input_frame, width=20, font=('Arial', 10))
        self.expense_amount.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Description:", bg='white', font=('Arial', 10)).grid(row=1, column=2, sticky='w', pady=5, padx=5)
        self.expense_desc = tk.Entry(input_frame, width=20, font=('Arial', 10))
        self.expense_desc.grid(row=1, column=3, padx=10, pady=5)
        
        tk.Label(input_frame, text="Expense Date (YYYY-MM-DD):", bg='white', font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5, padx=5)
        self.expense_date = tk.Entry(input_frame, width=20, font=('Arial', 10))
        self.expense_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.expense_date.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(input_frame, text="Payment Status:", bg='white', font=('Arial', 10)).grid(row=2, column=2, sticky='w', pady=5, padx=5)
        self.expense_status = ttk.Combobox(input_frame, values=['Pending', 'Paid', 'Cancelled'], width=18, font=('Arial', 10))
        self.expense_status.set('Pending')
        self.expense_status.grid(row=2, column=3, padx=10, pady=5)
        
        btn_frame = tk.Frame(input_frame, bg='white')
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="Load Students", bg='#3498db', fg='white',
                  command=self.load_expense_students).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Add Expense", bg='#27ae60', fg='white',
                  command=self.add_expense).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Clear", bg='#95a5a6', fg='white',
                  command=self.clear_expense_form).pack(side='left', padx=5)
        
        list_frame = tk.Frame(parent, bg='white')
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        tk.Label(list_frame, text="Expense Records", font=('Arial', 14, 'bold'),
                 bg='white').pack(pady=10)
        
        columns = ('ID', 'Student', 'Type', 'Amount', 'Description', 'Date', 'Status')
        self.expense_tree_admin = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.expense_tree_admin.heading(col, text=col)
            if col == 'Description':
                self.expense_tree_admin.column(col, width=200)
            else:
                self.expense_tree_admin.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.expense_tree_admin.yview)
        self.expense_tree_admin.configure(yscrollcommand=scrollbar.set)
        
        self.expense_tree_admin.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        btn_frame2 = tk.Frame(list_frame, bg='white')
        btn_frame2.pack(pady=10)
        
        tk.Button(btn_frame2, text="Refresh", bg='#3498db', fg='white',
                  command=self.load_expenses).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Update Status", bg='#f39c12', fg='white',
                  command=self.update_expense_status).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Delete", bg='#e74c3c', fg='white',
                  command=self.delete_expense).pack(side='left', padx=5)
        tk.Button(btn_frame2, text="Export to Excel", bg='#27ae60', fg='white',
                  command=self.export_expenses).pack(side='left', padx=5)
        
        self.load_expense_students()
        self.load_expenses()
    
    def load_expense_students(self):
        results = DatabaseManager.execute_query(
            "SELECT student_id, name, roll_number FROM students WHERE status='Active' ORDER BY name", 
            fetch=True
        )
        if results:
            student_list = [f"{row[0]} - {row[1]} ({row[2]})" for row in results]
            self.expense_student['values'] = student_list
    
    def clear_expense_form(self):
        self.expense_amount.delete(0, tk.END)
        self.expense_desc.delete(0, tk.END)
        self.expense_type.set('')
        self.expense_status.set('Pending')
    
    def add_expense(self):
        try:
            student_data = self.expense_student.get()
            if not student_data:
                messagebox.showwarning("Error", "Select a student!")
                return
            
            student_id = int(student_data.split(' - ')[0])
            exp_type = self.expense_type.get()
            amount = float(self.expense_amount.get())
            description = self.expense_desc.get()
            exp_date = self.expense_date.get()
            status = self.expense_status.get()
            
            if not all([exp_type, amount, exp_date]):
                messagebox.showwarning("Error", "Fill all required fields!")
                return
            
            query = """INSERT INTO expenses (student_id, expense_type, amount, description, 
                       expense_date, payment_status, created_by) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            
            if DatabaseManager.execute_query(query, (student_id, exp_type, amount, 
                                                    description, exp_date, status, self.username)):
                messagebox.showinfo("Success", "Expense added successfully!")
                self.clear_expense_form()
                self.load_expenses()
        except ValueError:
            messagebox.showerror("Error", "Invalid amount!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")
    
    def load_expenses(self):
        for item in self.expense_tree_admin.get_children():
            self.expense_tree_admin.delete(item)
        
        query = """SELECT e.expense_id, s.name, e.expense_type, e.amount, e.description, 
                   e.expense_date, e.payment_status 
                   FROM expenses e JOIN students s ON e.student_id = s.student_id 
                   ORDER BY e.expense_date DESC"""
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if results:
            for row in results:
                self.expense_tree_admin.insert('', 'end', values=row)
    
    def update_expense_status(self):
        selected = self.expense_tree_admin.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an expense!")
            return
        
        item = self.expense_tree_admin.item(selected[0])
        expense_id = item['values'][0]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Update Status")
        dialog.geometry("300x150")
        dialog.configure(bg='white')
        
        tk.Label(dialog, text="Select New Status:", bg='white', font=('Arial', 12)).pack(pady=20)
        status_var = tk.StringVar()
        status_combo = ttk.Combobox(dialog, textvariable=status_var, values=['Pending', 'Paid', 'Cancelled'], width=20)
        status_combo.pack(pady=10)
        
        def update():
            new_status = status_var.get()
            if new_status:
                query = "UPDATE expenses SET payment_status = %s WHERE expense_id = %s"
                if DatabaseManager.execute_query(query, (new_status, expense_id)):
                    messagebox.showinfo("Success", f"Status updated to {new_status}")
                    dialog.destroy()
                    self.load_expenses()
        
        tk.Button(dialog, text="Update", bg='#27ae60', fg='white', command=update).pack(pady=10)

    def delete_expense(self):
        selected = self.expense_tree_admin.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an expense record to delete!")
            return

        item = self.expense_tree_admin.item(selected[0])
        expense_id = item['values'][0]

        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this expense record?"):
            query = "DELETE FROM expenses WHERE expense_id = %s"
            if DatabaseManager.execute_query(query, (expense_id,)):
                messagebox.showinfo("Success", "Expense record deleted successfully!")
                self.load_expenses()

    def export_expenses(self):
        query = """SELECT e.expense_id, s.name, s.roll_number, e.expense_type, e.amount, 
                   e.description, e.expense_date, e.payment_status, e.created_by
                   FROM expenses e JOIN students s ON e.student_id = s.student_id
                   ORDER BY e.expense_date DESC"""
        results = DatabaseManager.execute_query(query, fetch=True)
        
        if not results:
            messagebox.showinfo("Export", "No expense records to export!")
            return
        
        df = pd.DataFrame(results, columns=['ID', 'Student Name', 'Roll Number', 'Type', 'Amount',
                                           'Description', 'Date', 'Status', 'Created By'])
        
        file_path = f"expenses_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(file_path, index=False)
        
        messagebox.showinfo("Success", f"Exported to:\n{os.path.abspath(file_path)}")

    # ========================================================================
    # REPORTS MODULE
    # ========================================================================
    def open_reports(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
                  
        tk.Label(container, text="📈 Reports & Statements", font=('Arial', 20, 'bold'),
                 bg='#ecf0f1').pack(pady=10)

        # Payslip Generation Frame
        payslip_frame = tk.LabelFrame(container, text="Generate Employee Payslip (PDF)",
                                      font=('Arial', 12, 'bold'), bg='white', padx=20, pady=20)
        payslip_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(payslip_frame, text="Select Payroll Record:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5)
        self.report_payroll_combo = ttk.Combobox(payslip_frame, width=50, font=('Arial', 10), state='readonly')
        self.report_payroll_combo.grid(row=0, column=1, padx=5, pady=5)
        
        btn_frame1 = tk.Frame(payslip_frame, bg='white')
        btn_frame1.grid(row=1, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame1, text="Load Records", bg='#3498db', fg='white', command=self.load_payroll_for_reports).pack(side='left', padx=10)
        tk.Button(btn_frame1, text="Generate Payslip", bg='#27ae60', fg='white', command=self.generate_payslip_pdf).pack(side='left', padx=10)

        # Student Statement Frame
        student_frame = tk.LabelFrame(container, text="Generate Student Statement (PDF)",
                                     font=('Arial', 12, 'bold'), bg='white', padx=20, pady=20)
        student_frame.pack(fill='x', expand=True, padx=20, pady=10)

        tk.Label(student_frame, text="Select Student:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5)
        self.report_student_combo = ttk.Combobox(student_frame, width=50, font=('Arial', 10), state='readonly')
        self.report_student_combo.grid(row=0, column=1, padx=5, pady=5)

        btn_frame2 = tk.Frame(student_frame, bg='white')
        btn_frame2.grid(row=1, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame2, text="Load Students", bg='#3498db', fg='white', command=self.load_students_for_reports).pack(side='left', padx=10)
        tk.Button(btn_frame2, text="Generate Statement", bg='#27ae60', fg='white', command=self.generate_statement_pdf).pack(side='left', padx=10)

        self.load_payroll_for_reports()
        self.load_students_for_reports()

    def load_payroll_for_reports(self):
        query = """SELECT p.payroll_id, e.name, p.month, p.year
                   FROM payroll p JOIN employees e ON p.emp_id = e.emp_id
                   ORDER BY p.year DESC, p.month DESC"""
        results = DatabaseManager.execute_query(query, fetch=True)
        if results:
            payroll_list = [f"{r[0]} - {r[1]} ({r[2]} {r[3]})" for r in results]
            self.report_payroll_combo['values'] = payroll_list
            self.report_payroll_combo.set('')

    def load_students_for_reports(self):
        query = "SELECT student_id, name, roll_number FROM students ORDER BY name"
        results = DatabaseManager.execute_query(query, fetch=True)
        if results:
            student_list = [f"{r[0]} - {r[1]} ({r[2]})" for r in results]
            self.report_student_combo['values'] = student_list
            self.report_student_combo.set('')

    def generate_payslip_pdf(self):
        selection = self.report_payroll_combo.get()
        if not selection:
            messagebox.showwarning("Warning", "Select a payroll record!")
            return
        
        payroll_id = int(selection.split(' - ')[0])
        
        query = """SELECT e.name, e.designation, e.department, p.month, p.year, 
                   p.base_salary, p.allowances, p.deductions, p.net_salary, p.payment_date
                   FROM payroll p JOIN employees e ON p.emp_id = e.emp_id
                   WHERE p.payroll_id = %s"""
        result = DatabaseManager.execute_query(query, (payroll_id,), fetch=True)
        
        if not result:
            messagebox.showerror("Error", "Could not fetch payslip data.")
            return

        data = result[0]
        emp_name, designation, department, month, year, base, allow, deduct, net, pay_date = data

        file_path = f"Payslip_{emp_name.replace(' ', '_')}_{month}_{year}.pdf"
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("<b>COMPANY NAME</b>", styles['Title']))
        elements.append(Paragraph("Company Address, City, State, ZIP", styles['Normal']))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(f"<b>Payslip for {month} {year}</b>", styles['h2']))
        elements.append(Spacer(1, 24))

        emp_details = [
            [f"<b>Employee Name:</b>", emp_name],
            [f"<b>Designation:</b>", designation],
            [f"<b>Department:</b>", department],
            [f"<b>Payment Date:</b>", str(pay_date)],
        ]
        emp_table = Table(emp_details, colWidths=[120, 300])
        emp_table.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'LEFT'), ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold')]))
        elements.append(emp_table)
        elements.append(Spacer(1, 24))

        salary_data = [
            ['<b>Earnings</b>', '<b>Amount (₹)</b>', '<b>Deductions</b>', '<b>Amount (₹)</b>'],
            ['Base Salary', f"{base:,.2f}", 'Taxes/Other', f"{deduct:,.2f}"],
            ['Allowances', f"{allow:,.2f}", '', ''],
            ['', '', '', ''],
            ['<b>Total Earnings</b>', f"<b>{(base + allow):,.2f}</b>", '<b>Total Deductions</b>', f"<b>{deduct:,.2f}</b>"],
            ['', '', '<b>Net Salary</b>', f"<b>{net:,.2f}</b>"]
        ]

        salary_table = Table(salary_data, colWidths=[120, 120, 120, 120])
        salary_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (3,0), colors.grey), ('TEXTCOLOR', (0,0), (3,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12), ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black)
        ]))
        elements.append(salary_table)
        elements.append(Spacer(1, 48))
        elements.append(Paragraph("This is a computer-generated payslip.", styles['Italic']))

        try:
            doc.build(elements)
            messagebox.showinfo("Success", f"Payslip generated:\n{os.path.abspath(file_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {e}")

    def generate_statement_pdf(self):
        selection = self.report_student_combo.get()
        if not selection:
            messagebox.showwarning("Warning", "Select a student!")
            return
            
        student_id = int(selection.split(' - ')[0])
        
        s_query = "SELECT name, roll_number, course, semester FROM students WHERE student_id = %s"
        s_result = DatabaseManager.execute_query(s_query, (student_id,), fetch=True)
        
        e_query = "SELECT expense_type, amount, expense_date, payment_status FROM expenses WHERE student_id = %s ORDER BY expense_date DESC"
        e_results = DatabaseManager.execute_query(e_query, (student_id,), fetch=True)
        
        if not s_result:
            messagebox.showerror("Error", "Could not fetch student data.")
            return

        s_data = s_result[0]
        s_name, roll_no, course, semester = s_data

        file_path = f"Statement_{s_name.replace(' ', '_')}_{roll_no}.pdf"
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("<b>INSTITUTION NAME</b>", styles['Title']))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(f"<b>Expense Statement</b>", styles['h2']))
        elements.append(Spacer(1, 24))

        student_details = [
            [f"<b>Student Name:</b>", s_name], [f"<b>Roll Number:</b>", roll_no],
            [f"<b>Course:</b>", course], [f"<b>Semester:</b>", str(semester)],
            [f"<b>Date Generated:</b>", datetime.now().strftime('%Y-%m-%d')],
        ]
        student_table = Table(student_details, colWidths=[120, 300])
        student_table.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'LEFT'), ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold')]))
        elements.append(student_table)
        elements.append(Spacer(1, 24))

        if not e_results:
            elements.append(Paragraph("No expense records found for this student.", styles['Normal']))
        else:
            table_data = [['<b>Date</b>', '<b>Expense Type</b>', '<b>Amount (₹)</b>', '<b>Status</b>']]
            total_due = 0
            total_paid = 0
            for row in e_results:
                exp_type, amount, exp_date, status = row
                table_data.append([str(exp_date), exp_type, f"{amount:,.2f}", status])
                if status == 'Paid': total_paid += amount
                elif status == 'Pending': total_due += amount
            
            expense_table = Table(table_data, colWidths=[100, 200, 100, 100])
            expense_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            elements.append(expense_table)
            elements.append(Spacer(1, 24))
            
            summary_text = f"<b>Summary:</b> Total Paid: ₹{total_paid:,.2f} | Total Due: ₹{total_due:,.2f}"
            elements.append(Paragraph(summary_text, styles['h3']))

        try:
            doc.build(elements)
            messagebox.showinfo("Success", f"Statement generated:\n{os.path.abspath(file_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {e}")
    
    # ========================================================================
    # BACKUP MODULE
    # ========================================================================
    def open_backup(self):
        self.clear_content()
        
        container = tk.Frame(self.root, bg='#ecf0f1')
        container.pack(fill='both', expand=True)
        
        tk.Button(container, text="← Back", command=self.create_main_menu,
                  bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                  relief='flat', padx=20, pady=5).pack(anchor='w', padx=20, pady=10)
                  
        tk.Label(container, text="💾 Backup & Restore", font=('Arial', 20, 'bold'),
                 bg='#ecf0f1').pack(pady=10)

        backup_frame = tk.LabelFrame(container, text="Perform Backup",
                                     font=('Arial', 12, 'bold'), bg='white', padx=20, pady=20)
        backup_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(backup_frame, text="Select tables to back up:", bg='white').pack(anchor='w')
        
        self.backup_vars = {}
        tables = ['users', 'employees', 'payroll', 'students', 'expenses']
        for table in tables:
            var = tk.BooleanVar(value=True)
            chk = tk.Checkbutton(backup_frame, text=table, variable=var, bg='white')
            chk.pack(anchor='w', padx=20)
            self.backup_vars[table] = var

        tk.Button(backup_frame, text="Start Backup", bg='#34495e', fg='white', command=self.perform_backup).pack(pady=20)

        log_frame = tk.LabelFrame(container, text="Backup Log",
                                   font=('Arial', 12, 'bold'), bg='white', padx=20, pady=20)
        log_frame.pack(fill='both', expand=True, padx=20, pady=10)

        columns = ('ID', 'File', 'Performed By', 'Status', 'Time')
        self.backup_log_tree = ttk.Treeview(log_frame, columns=columns, show='headings', height=10)
        for col in columns:
            self.backup_log_tree.heading(col, text=col)
        self.backup_log_tree.column('File', width=200)
        self.backup_log_tree.pack(fill='both', expand=True)
        self.load_backup_log()

    def perform_backup(self):
        selected_tables = [table for table, var in self.backup_vars.items() if var.get()]
        if not selected_tables:
            messagebox.showwarning("Warning", "Select at least one table to back up.")
            return

        backup_dir = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        try:
            os.makedirs(backup_dir)
            
            for table in selected_tables:
                query = f"SELECT * FROM {table}"
                # Use pandas to read directly from SQL connection for simplicity
                connection = DatabaseManager.get_connection()
                if connection:
                    df = pd.read_sql(query, connection)
                    file_path = os.path.join(backup_dir, f"{table}.csv")
                    df.to_csv(file_path, index=False)
                    connection.close()

            log_query = "INSERT INTO backup_log (backup_file, performed_by, status) VALUES (%s, %s, %s)"
            DatabaseManager.execute_query(log_query, (backup_dir, self.username, 'Success'))
            self.load_backup_log()
            messagebox.showinfo("Success", f"Backup completed successfully!\nFiles saved in: {os.path.abspath(backup_dir)}")

        except Exception as e:
            log_query = "INSERT INTO backup_log (backup_file, performed_by, status) VALUES (%s, %s, %s)"
            DatabaseManager.execute_query(log_query, (backup_dir, self.username, f'Failed: {e}'))
            self.load_backup_log()
            messagebox.showerror("Error", f"Backup failed: {e}")

    def load_backup_log(self):
        for item in self.backup_log_tree.get_children():
            self.backup_log_tree.delete(item)
        
        results = DatabaseManager.execute_query("SELECT * FROM backup_log ORDER BY backup_id DESC", fetch=True)
        if results:
            for row in results:
                self.backup_log_tree.insert('', 'end', values=row)

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == "__main__":
    LoginWindow()