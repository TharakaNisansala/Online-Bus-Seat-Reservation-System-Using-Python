"""
Main Application File - Integrates all modules with Real-Time Validation
This file brings together all 4 parts of the project
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime

# Import all modules (make sure all 4 files are in the same directory)
from database_auth import DatabaseManager, LoginWindow
from seat_booking import SeatBookingManager
from payment_ticket import PaymentManager, TicketManager
from user_admin import UserBookingManager, FeedbackManager, AdminPanel


class BusReservationSystem:
    """Main application class that integrates all modules"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Online Bus Seat Reservation System")
        self.root.geometry("1400x850")
        self.root.configure(bg="#f7fafc")
        
        # Initialize database manager (Part 1)
        self.db_manager = DatabaseManager()
        
        # User session info
        self.current_user_id = None
        self.current_username = None
        self.is_admin = False
        
        # Module managers (will be initialized after login)
        self.seat_manager = None
        self.user_booking_manager = None
        self.feedback_manager = None
        self.admin_panel = None
        
        # Start with login screen
        self.show_login()
    
    def show_login(self):
        """Show login window (Part 1)"""
        for widget in self.root.winfo_children():
            widget.destroy()
        LoginWindow(self.root, self.db_manager, self.on_login_success)
    
    def on_login_success(self, user_id, username, is_admin):
        """Handle successful login"""
        self.current_user_id = user_id
        self.current_username = username
        self.is_admin = is_admin
        
        # Initialize module managers with user info
        user_info = (user_id, username, is_admin)
        self.seat_manager = SeatBookingManager(self.root, self.db_manager, user_info)
        self.user_booking_manager = UserBookingManager(self.db_manager, user_id)
        self.feedback_manager = FeedbackManager(self.db_manager, user_id)
        self.admin_panel = AdminPanel(self.db_manager)
        
        # Setup main UI
        self.setup_ui()
        self.seat_manager.render_seats()
        self.seat_manager.render_booked_list()
    
    def setup_ui(self):
        """Setup main application UI"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        main_frame = tk.Frame(self.root, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = tk.Frame(main_frame, bg="white")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header_frame, text="🚌 Online Bus Seat Reservation System", 
                font=("Arial", 18, "bold"), bg="white", fg="#0f172a").pack(side=tk.LEFT)
        
        user_frame = tk.Frame(header_frame, bg="white")
        user_frame.pack(side=tk.RIGHT)
        
        user_label = f"👤 {self.current_username}"
        if self.is_admin:
            user_label += " (Admin)"
        tk.Label(user_frame, text=user_label, bg="white", fg="#2b6cb0",
                font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        
        tk.Button(user_frame, text="📋 My Bookings", 
                 command=lambda: self.user_booking_manager.show_my_bookings(self.root),
                 bg="#2b6cb0", fg="white", font=("Arial", 9, "bold"),
                 padx=10, pady=5).pack(side=tk.LEFT, padx=2)
        
        tk.Button(user_frame, text="💬 Feedback", 
                 command=lambda: self.feedback_manager.show_feedback_window(self.root),
                 bg="#10b981", fg="white", font=("Arial", 9, "bold"),
                 padx=10, pady=5).pack(side=tk.LEFT, padx=2)
        
        if self.is_admin:
            tk.Button(user_frame, text="📊 Admin", 
                     command=lambda: self.admin_panel.show_admin_panel(self.root),
                     bg="#e53e3e", fg="white", font=("Arial", 9, "bold"),
                     padx=10, pady=5).pack(side=tk.LEFT, padx=2)
        
        tk.Button(user_frame, text="🚪 Logout", command=self.logout,
                 bg="white", fg="#2b6cb0", font=("Arial", 9, "bold"),
                 padx=10, pady=5, relief=tk.SOLID, bd=1).pack(side=tk.LEFT, padx=2)
        
        # Driver/Front indicator
        screen_frame = tk.Frame(main_frame, bg="#cfe3f9", relief=tk.RIDGE, bd=2)
        screen_frame.pack(fill=tk.X, pady=10)
        tk.Label(screen_frame, text="🚗 FRONT / DRIVER", bg="#cfe3f9", 
                fg="#044b84", font=("Arial", 12, "bold"), pady=8).pack()
        
        content_frame = tk.Frame(main_frame, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Seat layout (Part 2)
        left_frame = tk.Frame(content_frame, bg="white")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))
        
        self.seat_manager.availability_label = tk.Label(left_frame, text="", bg="white",
                                          fg="#2b6cb0", font=("Arial", 11, "bold"))
        self.seat_manager.availability_label.pack(pady=(0, 10))
        
        seats_container = tk.Frame(left_frame, bg="white", relief=tk.RIDGE, bd=1)
        seats_container.pack(pady=10)
        
        self.seat_manager.seats_frame = tk.Frame(seats_container, bg="white", padx=10, pady=10)
        self.seat_manager.seats_frame.pack()
        
        # Legend
        legend_frame = tk.Frame(left_frame, bg="white")
        legend_frame.pack(pady=10)
        
        self.create_legend_item(legend_frame, "#e6f0ff", "Available", 0)
        self.create_legend_item(legend_frame, "#2b6cb0", "Selected", 1)
        self.create_legend_item(legend_frame, "#fef2f2", "Booked", 2)
        
        # Right side - Booking form (Part 2)
        right_frame = tk.Frame(content_frame, bg="white", width=450)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        form_frame = tk.LabelFrame(right_frame, text="📝 Booking Form", bg="white",
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        form_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Bus Type Selection
        tk.Label(form_frame, text="Bus Type *", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.bus_type_var = tk.StringVar(value="private")
        
        bus_type_frame = tk.Frame(form_frame, bg="white")
        bus_type_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Radiobutton(bus_type_frame, text="Private Bus", variable=self.seat_manager.bus_type_var, 
                      value="private", bg="white", command=self.seat_manager.on_bus_type_change).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(bus_type_frame, text="Government Bus (SLTB)", variable=self.seat_manager.bus_type_var, 
                      value="government", bg="white", command=self.seat_manager.on_bus_type_change).pack(side=tk.LEFT, padx=5)
        
        # Route selection
        tk.Label(form_frame, text="Route *", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.route_var = tk.StringVar(value="A")
        self.seat_manager.route_combo = ttk.Combobox(form_frame, textvariable=self.seat_manager.route_var, 
                                   values=["A - Colombo → Kandy (AC)",
                                          "B - Colombo → Jaffna (Luxury)",
                                          "C - Colombo → Galle (Express)",
                                          "D - Colombo → Hikkaduwa (Express)",
                                          "E - Colombo → Akkaraipattu (Luxury)",
                                          "F - Colombo → Batticaloa (AC Bus)",
                                          "G - Colombo → Trincomalee (Express)"], state="readonly")
        self.seat_manager.route_combo.pack(fill=tk.X, pady=(0, 10))
        self.seat_manager.route_combo.bind('<<ComboboxSelected>>', lambda e: self.seat_manager.on_selection_change())
        
        # Date picker - WITH REAL-TIME VALIDATION BINDING
        tk.Label(form_frame, text="Date *", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.date_picker = DateEntry(form_frame, mindate=datetime.now().date(),
                                     date_pattern='yyyy-mm-dd')
        self.seat_manager.date_picker.pack(fill=tk.X, pady=(0, 10))
        # IMPORTANT: Bind date change to update available times
        self.seat_manager.date_picker.bind('<<DateEntrySelected>>', 
                                          lambda e: self.on_date_change())
        
        # Time selection - STORE REFERENCE FOR DYNAMIC UPDATES
        tk.Label(form_frame, text="Time *", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.time_var = tk.StringVar(value=self.seat_manager.TIMES[0])
        time_combo = ttk.Combobox(form_frame, textvariable=self.seat_manager.time_var,
                                 values=self.seat_manager.TIMES, state="readonly")
        time_combo.pack(fill=tk.X, pady=(0, 10))
        time_combo.bind('<<ComboboxSelected>>', lambda e: self.seat_manager.on_selection_change())
        
        # CRITICAL: Store reference to time dropdown for dynamic updates
        self.seat_manager.time_dropdown = time_combo
        
        # Initialize available times for current date
        self.seat_manager.update_time_dropdown()
        
        # Passenger details
        tk.Label(form_frame, text="Passenger Name *", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.name_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.seat_manager.name_var).pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="Phone * (+94XXXXXXXXX)", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.phone_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.seat_manager.phone_var).pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(form_frame, text="Email (Optional)", bg="white", fg="#6b7280").pack(anchor=tk.W)
        self.seat_manager.email_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.seat_manager.email_var).pack(fill=tk.X, pady=(0, 10))
        
        # Price display
        self.seat_manager.price_frame = tk.Frame(form_frame, bg="#f0f9ff", relief=tk.RIDGE, bd=1, padx=10, pady=8)
        self.seat_manager.price_frame.pack(fill=tk.X, pady=(0, 10))
        self.seat_manager.price_label = tk.Label(self.seat_manager.price_frame, text="Total: Rs. 0.00", 
                                    bg="#f0f9ff", fg="#2b6cb0", font=("Arial", 12, "bold"))
        self.seat_manager.price_label.pack()
        
        # Booking buttons
        btn_container = tk.Frame(form_frame, bg="white")
        btn_container.pack(fill=tk.X)
        
        tk.Button(btn_container, text="💳 Book & Pay", command=self.process_booking,
                 bg="#2b6cb0", fg="white", font=("Arial", 9, "bold"),
                 padx=8, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
        
        tk.Button(btn_container, text="🔄 Clear", command=self.seat_manager.clear_selection,
                 bg="white", fg="#2b6cb0", font=("Arial", 9, "bold"),
                 padx=8, pady=8, relief=tk.SOLID, bd=1).pack(side=tk.LEFT, expand=True, fill=tk.X)
        
        # Search booking (Part 4)
        search_frame = tk.LabelFrame(right_frame, text="🔍 Search Booking", bg="white",
                                    font=("Arial", 10, "bold"), padx=10, pady=10)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        search_container = tk.Frame(search_frame, bg="white")
        search_container.pack(fill=tk.X)
        
        self.search_var = tk.StringVar()
        tk.Entry(search_container, textvariable=self.search_var).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
        tk.Button(search_container, text="Search", command=self.search_booking,
                 bg="#2b6cb0", fg="white", font=("Arial", 9, "bold"),
                 padx=10, pady=5).pack(side=tk.LEFT)
        
        # Current bookings list
        booked_frame = tk.LabelFrame(right_frame, text="📋 Current Bookings", bg="white",
                                     font=("Arial", 10, "bold"), padx=10, pady=10)
        booked_frame.pack(fill=tk.BOTH, expand=True)
        
        self.seat_manager.count_label = tk.Label(booked_frame, text="0 seats booked", bg="white", fg="#6b7280")
        self.seat_manager.count_label.pack(anchor=tk.E)
        
        list_container = tk.Frame(booked_frame, bg="white", relief=tk.RIDGE, bd=1)
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.seat_manager.booked_listbox = tk.Text(list_container, height=10, bg="white",
                                      yscrollcommand=scrollbar.set, wrap=tk.WORD)
        self.seat_manager.booked_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.seat_manager.booked_listbox.yview)
        
        self.root.bind('<Escape>', lambda e: self.seat_manager.clear_selection())
    
    def on_date_change(self):
        """Handle date change event - updates available times and refreshes seats"""
        # Update available time slots based on new date
        self.seat_manager.update_time_dropdown()
        # Refresh seat display
        self.seat_manager.on_selection_change()
    
    def create_legend_item(self, parent, color, text, col):
        """Create legend item for seat status"""
        frame = tk.Frame(parent, bg="white")
        frame.pack(side=tk.LEFT, padx=10)
        
        box = tk.Frame(frame, bg=color, width=18, height=18, relief=tk.RIDGE, bd=1)
        box.pack(side=tk.LEFT, padx=(0, 5))
        box.pack_propagate(False)
        
        tk.Label(frame, text=text, bg="white", fg="#6b7280", 
                font=("Arial", 9)).pack(side=tk.LEFT)
    
    def process_booking(self):
        """Process booking with payment (Parts 2 & 3)"""
        # Use payment callback from Part 3
        payment_callback = lambda amount: PaymentManager.process_payment(self.root, amount)
        
        # Process booking using Part 2
        booked_tickets = self.seat_manager.book_selected(payment_callback)
        
        # Show ticket details using Part 3
        if booked_tickets:
            TicketManager.show_ticket_details(self.root, booked_tickets)
    
    def search_booking(self):
        """Search for booking (Part 4)"""
        ticket_id = self.search_var.get().strip().upper()
        
        if not ticket_id:
            messagebox.showwarning("Error", "Please enter ticket ID")
            return
        
        result = self.user_booking_manager.search_booking(ticket_id)
        if result:
            self.show_booking_details(result)
    
    def show_booking_details(self, result):
        """Show booking details window"""
        details_window = tk.Toplevel(self.root)
        details_window.title("📋 Booking Details")
        details_window.geometry("450x550")
        details_window.configure(bg="white")
        
        frame = tk.Frame(details_window, bg="white", padx=30, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)
        
        status_color = "#2b6cb0" if result[9] == 'active' else "#e53e3e"
        
        tk.Label(frame, text=f"🎫 Ticket #{result[0]}", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 10))
        
        tk.Label(frame, text=f"Status: {result[9].upper()}", bg="white",
                fg=status_color, font=("Arial", 12, "bold")).pack()
        
        info_frame = tk.Frame(frame, bg="#f0f9ff", relief=tk.RIDGE, bd=2, padx=15, pady=15)
        info_frame.pack(fill=tk.X, pady=20)
        
        details_list = [
            ("Route:", result[1]),
            ("Bus Type:", result[2].title()),
            ("Date:", result[3]),
            ("Time:", result[4]),
            ("Seat:", result[5]),
            ("Passenger:", result[6]),
            ("Phone:", result[7]),
            ("Price:", f"Rs. {result[8]:.2f}"),
            ("Booked:", datetime.fromisoformat(result[10]).strftime('%Y-%m-%d %H:%M'))
        ]
        
        for label, value in details_list:
            row = tk.Frame(info_frame, bg="#f0f9ff")
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=label, bg="#f0f9ff", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
            tk.Label(row, text=value, bg="#f0f9ff").pack(side=tk.LEFT, padx=(5, 0))
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=10)
        
        if result[9] == 'active':
            tk.Button(btn_frame, text="❌ Cancel Booking", 
                     command=lambda: self.cancel_and_close(result[0], result[8], details_window),
                     bg="#e53e3e", fg="white", font=("Arial", 10, "bold"),
                     padx=20, pady=8).pack(pady=5)
        
        tk.Button(btn_frame, text="Close", command=details_window.destroy,
                 bg="white", fg="#2b6cb0", font=("Arial", 10, "bold"),
                 padx=20, pady=8, relief=tk.SOLID, bd=1).pack()
    
    def cancel_and_close(self, ticket_id, price, window):
        """Cancel booking and close window"""
        self.user_booking_manager.cancel_booking(ticket_id, price)
        window.destroy()
        self.seat_manager.render_seats()
        self.seat_manager.render_booked_list()
    
    def logout(self):
        """Logout user"""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            self.current_user_id = None
            self.current_username = None
            self.is_admin = False
            self.show_login()


if __name__ == "__main__":
    root = tk.Tk()
    app = BusReservationSystem(root)
    root.mainloop()