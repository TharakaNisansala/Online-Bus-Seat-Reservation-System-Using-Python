"""
Part 1: Database Management and Authentication Module
Member 1: Handles database initialization, user management, and login/registration
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import re
import os

class DatabaseManager:
    """Handles all database operations"""
    def __init__(self, db_name='bus_reservation.db'):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_name = os.path.join(script_dir, db_name)
        self.init_database()
    
    def init_database(self):
        """Initialize database tables and default data"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Bookings table
        cursor.execute('''CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE NOT NULL,
            user_id INTEGER,
            route TEXT NOT NULL,
            bus_type TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            seat TEXT NOT NULL,
            passenger_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            price REAL NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        # Route prices table
        cursor.execute('''CREATE TABLE IF NOT EXISTS route_prices (
            route TEXT,
            bus_type TEXT,
            price REAL NOT NULL,
            description TEXT,
            PRIMARY KEY (route, bus_type)
        )''')
        
        # Feedback table
        cursor.execute('''CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            ticket_id TEXT,
            rating INTEGER,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        # Insert default route prices
        routes = [
            ('A', 'private', 1500.0, 'Colombo → Kandy (AC Bus)'),
            ('B', 'private', 2500.0, 'Colombo → Jaffna (Luxury)'),
            ('C', 'private', 1200.0, 'Colombo → Galle (Express)'),
            ('D', 'private', 1800.0, 'Colombo → Hikkaduwa (Express)'),
            ('E', 'private', 3000.0, 'Colombo → Akkaraipattu (Luxury)'),
            ('F', 'private', 2800.0, 'Colombo → Batticaloa (AC Bus)'),
            ('G', 'private', 2200.0, 'Colombo → Trincomalee (Express)')
        ]
        cursor.executemany('INSERT OR IGNORE INTO route_prices VALUES (?, ?, ?, ?)', routes)
        
        # Insert default admin user
        admin_pass = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute('INSERT OR IGNORE INTO users (username, password, email, is_admin) VALUES (?, ?, ?, ?)',
                      ('admin', admin_pass, 'admin@busreservation.com', 1))
        
        conn.commit()
        conn.close()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)


class LoginWindow:
    """Handles user login and registration interface"""
    def __init__(self, parent, db_manager, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Login / Register")
        self.window.geometry("400x550")
        self.window.configure(bg="#f7fafc")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.db_manager = db_manager
        self.callback = callback
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup login/register UI"""
        main_frame = tk.Frame(self.window, bg="white", padx=30, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="🚌 Bus Reservation", 
                font=("Arial", 18, "bold"), bg="white").pack(pady=(0, 20))
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Login Tab
        login_frame = tk.Frame(notebook, bg="white", padx=20, pady=20)
        notebook.add(login_frame, text="Login")
        
        tk.Label(login_frame, text="Username", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.login_username = tk.Entry(login_frame, font=("Arial", 11))
        self.login_username.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(login_frame, text="Password", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.login_password = tk.Entry(login_frame, show="*", font=("Arial", 11))
        self.login_password.pack(fill=tk.X, pady=(0, 20))
        
        tk.Button(login_frame, text="Login", command=self.login,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=10).pack(fill=tk.X)
        
        tk.Label(login_frame, text="Demo: admin / admin123", 
                bg="white", fg="#6b7280", font=("Arial", 8)).pack(pady=10)
        
        # Register Tab
        register_frame = tk.Frame(notebook, bg="white", padx=20, pady=20)
        notebook.add(register_frame, text="Register")
        
        tk.Label(register_frame, text="Username", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.reg_username = tk.Entry(register_frame, font=("Arial", 11))
        self.reg_username.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(register_frame, text="Password", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.reg_password = tk.Entry(register_frame, show="*", font=("Arial", 11))
        self.reg_password.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(register_frame, text="Email", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.reg_email = tk.Entry(register_frame, font=("Arial", 11))
        self.reg_email.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(register_frame, text="Phone (+94XXXXXXXXX)", bg="white").pack(anchor=tk.W, pady=(0, 5))
        self.reg_phone = tk.Entry(register_frame, font=("Arial", 11))
        self.reg_phone.pack(fill=tk.X, pady=(0, 20))
        
        tk.Button(register_frame, text="Register", command=self.register,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=10).pack(fill=tk.X)
    
    def login(self):
        """Handle user login"""
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        
        hashed_pass = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('SELECT id, username, is_admin FROM users WHERE username=? AND password=?',
                      (username, hashed_pass))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            self.callback(result[0], result[1], result[2])
            self.window.destroy()
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def register(self):
        """Handle user registration"""
        username = self.reg_username.get().strip()
        password = self.reg_password.get().strip()
        email = self.reg_email.get().strip()
        phone = self.reg_phone.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Username and password required")
            return
        
        if email and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            messagebox.showerror("Error", "Invalid email format")
            return
        
        if phone and not re.match(r'^\+94\d{9}$', phone):
            messagebox.showerror("Error", "Phone: +94XXXXXXXXX")
            return
        
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            hashed_pass = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('INSERT INTO users (username, password, email, phone) VALUES (?, ?, ?, ?)',
                          (username, hashed_pass, email, phone))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Registration successful! Please login.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")