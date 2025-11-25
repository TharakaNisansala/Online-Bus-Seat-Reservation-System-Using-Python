"""
Part 4: User Management and Admin Panel Module
Member 4: Handles user bookings, feedback, admin dashboard, analytics, and reports
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import sqlite3
from datetime import datetime
import json

class UserBookingManager:
    """Manages user's personal bookings"""
    
    def __init__(self, db_manager, user_id):
        self.db_manager = db_manager
        self.user_id = user_id
    
    def show_my_bookings(self, root):
        """Show user's bookings window"""
        bookings_window = tk.Toplevel(root)
        bookings_window.title("📋 My Bookings")
        bookings_window.geometry("750x550")
        bookings_window.configure(bg="white")
        
        frame = tk.Frame(bookings_window, bg="white", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="📋 My Bookings", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        notebook = ttk.Notebook(frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        active_frame = tk.Frame(notebook, bg="white")
        notebook.add(active_frame, text="Active Bookings")
        self.show_user_bookings(active_frame, 'active')
        
        past_frame = tk.Frame(notebook, bg="white")
        notebook.add(past_frame, text="Cancelled Bookings")
        self.show_user_bookings(past_frame, 'cancelled')
    
    def show_user_bookings(self, parent, status):
        """Display bookings for specific status"""
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT ticket_id, route, bus_type, date, time, seat, passenger_name, price, status, created_at
                         FROM bookings WHERE user_id=? AND status=?
                         ORDER BY date DESC, time DESC''',
                      (self.user_id, status))
        bookings = cursor.fetchall()
        conn.close()
        
        canvas = tk.Canvas(parent, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        if not bookings:
            tk.Label(scrollable_frame, text="No bookings found", bg="white",
                    fg="#6b7280", font=("Arial", 12)).pack(pady=50)
        else:
            for booking in bookings:
                booking_frame = tk.Frame(scrollable_frame, bg="#f0f9ff", relief=tk.RIDGE,
                                        bd=2, padx=15, pady=10)
                booking_frame.pack(fill=tk.X, pady=5, padx=10)
                
                header = tk.Frame(booking_frame, bg="#f0f9ff")
                header.pack(fill=tk.X)
                
                tk.Label(header, text=f"🎫 {booking[0]}", bg="#f0f9ff",
                        font=("Arial", 11, "bold")).pack(side=tk.LEFT)
                
                tk.Label(header, text=f"Rs. {booking[7]:.2f}", bg="#f0f9ff",
                        fg="#2b6cb0", font=("Arial", 11, "bold")).pack(side=tk.RIGHT)
                
                tk.Label(booking_frame, text=f"Route: {booking[1]} ({booking[2].title()}) | Seat: {booking[5]}",
                        bg="#f0f9ff").pack(anchor=tk.W)
                tk.Label(booking_frame, text=f"Date: {booking[3]} | Time: {booking[4]}",
                        bg="#f0f9ff").pack(anchor=tk.W)
                tk.Label(booking_frame, text=f"Passenger: {booking[6]}", bg="#f0f9ff").pack(anchor=tk.W)
                
                if status == 'active':
                    btn_frame = tk.Frame(booking_frame, bg="#f0f9ff")
                    btn_frame.pack(fill=tk.X, pady=(5, 0))
                    
                    tk.Button(btn_frame, text="❌ Cancel Booking", 
                             command=lambda tid=booking[0], p=booking[7]: self.cancel_booking(tid, p),
                             bg="#e53e3e", fg="white", font=("Arial", 9, "bold"),
                             padx=10, pady=5).pack(side=tk.LEFT, padx=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def cancel_booking(self, ticket_id, price):
        """Cancel a booking"""
        confirm = messagebox.askyesno("Confirm Cancellation",
            f"Cancel booking {ticket_id}?\n\n"
            f"Refund Amount: Rs. {price:.2f}\n\n"
            f"The refund will be processed to your original payment method within 5-7 business days.\n\n"
            f"This action cannot be undone. Continue?")
        
        if not confirm:
            return
        
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE bookings SET status='cancelled' WHERE ticket_id=?", (ticket_id,))
        conn.commit()
        conn.close()
        
        messagebox.showinfo("Cancelled", 
            f"✅ Booking cancelled successfully!\n\n"
            f"Refund of Rs. {price:.2f} will be processed within 5-7 business days.\n\n"
            f"You will receive a confirmation email/SMS shortly.")
    
    def search_booking(self, ticket_id):
        """Search for a booking by ticket ID"""
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT ticket_id, route, bus_type, date, time, seat, passenger_name, phone, price, status, created_at
                         FROM bookings WHERE ticket_id=?''', (ticket_id,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            messagebox.showinfo("Not Found", f"No booking found with ticket ID: {ticket_id}")
            return None
        
        return result


class FeedbackManager:
    """Manages user feedback"""
    
    def __init__(self, db_manager, user_id):
        self.db_manager = db_manager
        self.user_id = user_id
    
    def show_feedback_window(self, root):
        """Show feedback submission window"""
        feedback_window = tk.Toplevel(root)
        feedback_window.title("💬 User Feedback")
        feedback_window.geometry("500x450")
        feedback_window.configure(bg="white")
        
        frame = tk.Frame(feedback_window, bg="white", padx=30, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="💬 Share Your Feedback", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        tk.Label(frame, text="Select a recent booking (optional):", bg="white").pack(anchor=tk.W, pady=(0, 5))
        
        # Get user's recent bookings
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT ticket_id FROM bookings WHERE user_id=? AND status='active'
                         ORDER BY created_at DESC LIMIT 10''', (self.user_id,))
        tickets = ["General Feedback"] + [row[0] for row in cursor.fetchall()]
        conn.close()
        
        ticket_var = tk.StringVar(value=tickets[0])
        ticket_combo = ttk.Combobox(frame, textvariable=ticket_var, values=tickets, state="readonly")
        ticket_combo.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(frame, text="Rating:", bg="white").pack(anchor=tk.W, pady=(0, 5))
        
        rating_var = tk.IntVar(value=5)
        rating_frame = tk.Frame(frame, bg="white")
        rating_frame.pack(anchor=tk.W, pady=(0, 15))
        
        for i in range(1, 6):
            tk.Radiobutton(rating_frame, text=f"{'⭐' * i}", variable=rating_var, 
                          value=i, bg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame, text="Comments:", bg="white").pack(anchor=tk.W, pady=(0, 5))
        
        comment_text = tk.Text(frame, height=8, font=("Arial", 10), wrap=tk.WORD)
        comment_text.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        def submit_feedback():
            ticket_id = ticket_var.get() if ticket_var.get() != "General Feedback" else None
            rating = rating_var.get()
            comment = comment_text.get("1.0", tk.END).strip()
            
            if not comment:
                messagebox.showwarning("Error", "Please enter your feedback")
                return
            
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute('''INSERT INTO feedback (user_id, ticket_id, rating, comment)
                            VALUES (?, ?, ?, ?)''', (self.user_id, ticket_id, rating, comment))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", "Thank you for your feedback!\n\nYour input helps us improve our service.")
            feedback_window.destroy()
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack()
        
        tk.Button(btn_frame, text="Submit Feedback", command=submit_feedback,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=20, pady=10).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Cancel", command=feedback_window.destroy,
                 bg="white", fg="#2b6cb0", font=("Arial", 11, "bold"),
                 padx=20, pady=10, relief=tk.SOLID, bd=1).pack(side=tk.LEFT, padx=5)


class AdminPanel:
    """Admin dashboard and analytics"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def show_admin_panel(self, root):
        """Show admin dashboard"""
        admin_window = tk.Toplevel(root)
        admin_window.title("📊 Admin Dashboard")
        admin_window.geometry("950x650")
        admin_window.configure(bg="white")
        
        frame = tk.Frame(admin_window, bg="white", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="📊 Admin Dashboard", bg="white",
                font=("Arial", 18, "bold")).pack(pady=(0, 20))
        
        notebook = ttk.Notebook(frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        bookings_frame = tk.Frame(notebook, bg="white")
        notebook.add(bookings_frame, text="All Bookings")
        self.show_all_bookings(bookings_frame)
        
        analytics_frame = tk.Frame(notebook, bg="white")
        notebook.add(analytics_frame, text="Analytics")
        self.show_analytics(analytics_frame)
        
        feedback_frame = tk.Frame(notebook, bg="white")
        notebook.add(feedback_frame, text="User Feedback")
        self.show_admin_feedback(feedback_frame)
        
        reports_frame = tk.Frame(notebook, bg="white")
        notebook.add(reports_frame, text="Reports")
        self.show_reports(reports_frame)
    
    def show_all_bookings(self, parent):
        """Display all bookings in a table"""
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT ticket_id, route, bus_type, date, time, seat, passenger_name, phone, price, status
                         FROM bookings ORDER BY date DESC, time DESC LIMIT 100''')
        bookings = cursor.fetchall()
        conn.close()
        
        tree_frame = tk.Frame(parent, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tree_scroll = tk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        tree = ttk.Treeview(tree_frame, yscrollcommand=tree_scroll.set,
                           columns=('Ticket', 'Route', 'Bus', 'Date', 'Time', 'Seat', 'Passenger', 'Phone', 'Price', 'Status'),
                           show='headings', height=20)
        
        for col in ('Ticket', 'Route', 'Bus', 'Date', 'Time', 'Seat', 'Passenger', 'Phone', 'Price', 'Status'):
            tree.heading(col, text=col)
        
        tree.column('Ticket', width=80)
        tree.column('Route', width=50)
        tree.column('Bus', width=70)
        tree.column('Date', width=90)
        tree.column('Time', width=60)
        tree.column('Seat', width=50)
        tree.column('Passenger', width=100)
        tree.column('Phone', width=110)
        tree.column('Price', width=70)
        tree.column('Status', width=70)
        
        for booking in bookings:
            tree.insert('', tk.END, values=booking)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=tree.yview)
    
    def show_analytics(self, parent):
        """Show analytics and statistics"""
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT SUM(price) FROM bookings WHERE status='active'")
        total_revenue = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE status='active'")
        total_bookings = cursor.fetchone()[0]
        
        cursor.execute('''SELECT route, bus_type, COUNT(*), SUM(price) FROM bookings 
                         WHERE status='active' GROUP BY route, bus_type''')
        route_stats = cursor.fetchall()
        
        conn.close()
        
        stats_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(stats_frame, text="📊 Statistics", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        cards_frame = tk.Frame(stats_frame, bg="white")
        cards_frame.pack(fill=tk.X, pady=10)
        
        self.create_stat_card(cards_frame, "Total Revenue", f"Rs. {total_revenue:.2f}", "#2b6cb0")
        self.create_stat_card(cards_frame, "Total Bookings", str(total_bookings), "#10b981")
        
        tk.Label(stats_frame, text="Revenue by Route", bg="white",
                font=("Arial", 14, "bold")).pack(anchor=tk.W, pady=(20, 10))
        
        for route, bus_type, count, revenue in route_stats:
            route_frame = tk.Frame(stats_frame, bg="#f0f9ff", relief=tk.RIDGE, bd=1,
                                  padx=15, pady=10)
            route_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(route_frame, text=f"Route {route} ({bus_type.title()})", bg="#f0f9ff",
                    font=("Arial", 12, "bold")).pack(side=tk.LEFT)
            tk.Label(route_frame, text=f"{count} bookings | Rs. {revenue:.2f}",
                    bg="#f0f9ff", fg="#2b6cb0").pack(side=tk.RIGHT)
    
    def create_stat_card(self, parent, title, value, color):
        """Create a statistics card"""
        card = tk.Frame(parent, bg=color, relief=tk.RIDGE, bd=2, padx=20, pady=15)
        card.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)
        
        tk.Label(card, text=title, bg=color, fg="white", font=("Arial", 11)).pack()
        tk.Label(card, text=value, bg=color, fg="white", font=("Arial", 18, "bold")).pack()
    
    def show_admin_feedback(self, parent):
        """Show all user feedback"""
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT f.rating, f.comment, f.ticket_id, u.username, f.created_at
                         FROM feedback f
                         JOIN users u ON f.user_id = u.id
                         ORDER BY f.created_at DESC LIMIT 50''')
        feedbacks = cursor.fetchall()
        conn.close()
        
        canvas = tk.Canvas(parent, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        if not feedbacks:
            tk.Label(scrollable_frame, text="No feedback yet", bg="white",
                    fg="#6b7280", font=("Arial", 12)).pack(pady=50)
        else:
            for fb in feedbacks:
                fb_frame = tk.Frame(scrollable_frame, bg="#f0f9ff", relief=tk.RIDGE,
                                   bd=2, padx=15, pady=10)
                fb_frame.pack(fill=tk.X, pady=5, padx=10)
                
                header = tk.Frame(fb_frame, bg="#f0f9ff")
                header.pack(fill=tk.X)
                
                tk.Label(header, text=f"{'⭐' * fb[0]}", bg="#f0f9ff",
                        font=("Arial", 12)).pack(side=tk.LEFT)
                
                tk.Label(header, text=datetime.fromisoformat(fb[4]).strftime('%Y-%m-%d %H:%M'),
                        bg="#f0f9ff", fg="#6b7280", font=("Arial", 9)).pack(side=tk.RIGHT)
                
                tk.Label(fb_frame, text=f"User: {fb[3]} | Ticket: {fb[2] or 'General'}",
                        bg="#f0f9ff", font=("Arial", 9)).pack(anchor=tk.W)
                
                tk.Label(fb_frame, text=fb[1], bg="#f0f9ff", wraplength=800,
                        justify=tk.LEFT).pack(anchor=tk.W, pady=(5, 0))
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
    
    def show_reports(self, parent):
        """Show reports generation interface"""
        reports_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        reports_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(reports_frame, text="📄 Generate Reports", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        tk.Label(reports_frame, text="Select Date Range:", bg="white",
                font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        date_frame = tk.Frame(reports_frame, bg="white")
        date_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(date_frame, text="From:", bg="white").pack(side=tk.LEFT, padx=(0, 5))
        from_date = DateEntry(date_frame, date_pattern='yyyy-mm-dd')
        from_date.pack(side=tk.LEFT, padx=5)
        
        tk.Label(date_frame, text="To:", bg="white").pack(side=tk.LEFT, padx=(20, 5))
        to_date = DateEntry(date_frame, date_pattern='yyyy-mm-dd')
        to_date.pack(side=tk.LEFT, padx=5)
        
        def generate_report():
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute('''SELECT * FROM bookings 
                             WHERE date BETWEEN ? AND ? AND status='active'
                             ORDER BY date, time''',
                          (from_date.get(), to_date.get()))
            results = cursor.fetchall()
            col_names = [desc[0] for desc in cursor.description]
            conn.close()
            
            if not results:
                messagebox.showinfo("No Data", "No bookings found in the selected date range")
                return
            
            filepath = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("CSV files", "*.csv")],
                initialfile=f"report_{from_date.get()}_{to_date.get()}.json")
            
            if filepath:
                if filepath.endswith('.json'):
                    with open(filepath, 'w') as f:
                        json.dump([dict(zip(col_names, row)) for row in results], f, indent=2)
                else:
                    import csv
                    with open(filepath, 'w', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(col_names)
                        writer.writerows(results)
                
                messagebox.showinfo("Success", 
                    f"Report generated successfully!\n\n"
                    f"Total Bookings: {len(results)}\n"
                    f"Saved to: {filepath}")
        
        tk.Button(reports_frame, text="📊 Generate Report", command=generate_report,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=30, pady=10).pack(pady=20)