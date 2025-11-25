"""
Enhanced Seat Selection and Booking Module with Real-Time Validation
Prevents booking of past time slots
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
import random
import string
import re
import sqlite3
import webbrowser

class SeatBookingManager:
    """Manages seat selection and booking operations with real-time validation"""
    
    def __init__(self, parent, db_manager, user_info):
        self.parent = parent
        self.db_manager = db_manager
        self.user_id, self.username, self.is_admin = user_info
        
        # Seat configuration
        self.ROWS = 10
        self.COLS = 4
        self.LETTERS = ['A', 'B', 'C', 'D']
        self.TIMES = ['06:00', '09:00', '12:00', '15:00', '18:00', '21:00']
        
        self.selected = set()
        self.seat_buttons = {}
        
        # UI components (to be set by main app)
        self.seats_frame = None
        self.availability_label = None
        self.price_label = None
        self.booked_listbox = None
        self.count_label = None
        
        # Form variables
        self.bus_type_var = None
        self.route_var = None
        self.date_picker = None
        self.time_var = None
        self.name_var = None
        self.phone_var = None
        self.email_var = None
    
    def is_time_slot_valid(self, date_str, time_str):
        """
        Check if the selected date and time is in the future
        Returns: (is_valid, message)
        """
        try:
            # Parse the selected date and time
            selected_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            
            # Get current time
            current_datetime = datetime.now()
            
            # Add a buffer of 30 minutes (bookings should be at least 30 min in advance)
            minimum_booking_time = current_datetime + timedelta(minutes=30)
            
            if selected_datetime < minimum_booking_time:
                time_diff = minimum_booking_time - selected_datetime
                hours = int(time_diff.total_seconds() // 3600)
                minutes = int((time_diff.total_seconds() % 3600) // 60)
                
                if selected_datetime < current_datetime:
                    return False, "This time slot has already passed."
                else:
                    return False, f"Please book at least 30 minutes in advance."
            
            return True, ""
            
        except ValueError as e:
            return False, "Invalid date or time format."
    
    def get_available_times_for_date(self, date_str):
        """
        Get list of available time slots for a given date
        Returns only future time slots for today, all slots for future dates
        """
        try:
            selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            current_datetime = datetime.now()
            today = current_datetime.date()
            
            available_times = []
            
            for time_str in self.TIMES:
                if selected_date > today:
                    # Future date - all times available
                    available_times.append(time_str)
                elif selected_date == today:
                    # Today - only future times with 30 min buffer
                    time_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
                    minimum_time = current_datetime + timedelta(minutes=30)
                    
                    if time_datetime >= minimum_time:
                        available_times.append(time_str)
                # Past dates - no times available
            
            return available_times
            
        except ValueError:
            return self.TIMES  # Return all times if date parsing fails
    
    def update_time_dropdown(self):
        """Update time dropdown based on selected date"""
        if not self.date_picker or not self.time_var:
            return
        
        date_str = self.date_picker.get()
        available_times = self.get_available_times_for_date(date_str)
        
        # Find the time dropdown widget and update it
        # This assumes you have a reference to the time dropdown
        # You'll need to pass this reference when initializing the class
        if hasattr(self, 'time_dropdown'):
            self.time_dropdown['values'] = available_times
            
            # If current selection is not available, reset to first available time
            if self.time_var.get() not in available_times:
                if available_times:
                    self.time_var.set(available_times[0])
                else:
                    self.time_var.set("")
                    messagebox.showinfo("No Available Times", 
                                      "No time slots available for this date.")
    
    def validate_booking_time(self):
        """Validate if booking time is valid before allowing seat selection"""
        date_str = self.date_picker.get()
        time_str = self.time_var.get()
        
        is_valid, message = self.is_time_slot_valid(date_str, time_str)
        
        if not is_valid:
            messagebox.showwarning("Invalid Time Slot", message)
            return False
        
        return True
    
    def seat_id(self, row, col):
        """Generate seat ID"""
        return f"{row}{self.LETTERS[col]}"
    
    def render_seats(self):
        """Render seat layout with time validation"""
        # Clear existing seats
        for widget in self.seats_frame.winfo_children():
            widget.destroy()
        self.seat_buttons.clear()
        
        # Check if time slot is valid
        if not self.validate_booking_time():
            # Disable seat selection for past times
            warning_label = tk.Label(
                self.seats_frame,
                text="⚠️ This time slot is not available\nPlease select a future date/time",
                font=("Arial", 12, "bold"),
                fg="#e53e3e",
                bg="#fef2f2",
                pady=20
            )
            warning_label.grid(row=0, column=0, columnspan=self.COLS, pady=50)
            
            if self.availability_label:
                self.availability_label.config(text="⚠️ Time slot not available")
            return
        
        total_seats = self.ROWS * self.COLS
        booked_count = len(self.get_current_bookings())
        available = total_seats - booked_count
        
        self.availability_label.config(text=f"🎫 {available}/{total_seats} seats available")
        
        for r in range(1, self.ROWS + 1):
            for c in range(self.COLS):
                seat = self.seat_id(r, c)
                
                btn = tk.Button(self.seats_frame, text=seat, width=4, height=2,
                              font=("Arial", 9, "bold"),
                              command=lambda s=seat: self.on_seat_click(s))
                
                padx = (0, 22) if c == 1 else (0, 0)
                btn.grid(row=r-1, column=c, padx=padx, pady=5)
                
                self.create_tooltip(btn, seat)
                self.seat_buttons[seat] = btn
                self.update_seat_appearance(seat, btn)
    
    def create_tooltip(self, widget, seat):
        """Create tooltip for seat"""
        def show_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            price = self.get_seat_price()
            
            label = tk.Label(tooltip, text=f"{seat}\nRs. {price:.2f}",
                           bg="#2b6cb0", fg="white", padx=8, pady=5,
                           font=("Arial", 9))
            label.pack()
            
            def hide():
                tooltip.destroy()
            
            widget.tooltip = tooltip
            widget.bind('<Leave>', lambda e: hide())
        
        widget.bind('<Enter>', show_tooltip)
    
    def update_seat_appearance(self, seat, btn):
        """Update seat button appearance based on status"""
        if self.is_booked(seat):
            btn.config(bg="#fef2f2", fg="#e53e3e", state=tk.DISABLED, relief=tk.RIDGE, bd=2)
        elif seat in self.selected:
            btn.config(bg="#2b6cb0", fg="white", state=tk.NORMAL, relief=tk.RAISED, bd=2)
        else:
            btn.config(bg="#e6f0ff", fg="#044b84", state=tk.NORMAL, relief=tk.RIDGE, bd=2)
    
    def on_seat_click(self, seat):
        """Handle seat selection with time validation"""
        # Revalidate time before allowing seat selection
        if not self.validate_booking_time():
            return
        
        if self.is_booked(seat):
            messagebox.showwarning("Already Booked", "This seat is already booked.")
            return
        
        if seat in self.selected:
            self.selected.remove(seat)
        else:
            self.selected.add(seat)
        
        self.update_seat_appearance(seat, self.seat_buttons[seat])
        self.update_price_display()
    
    def get_seat_price(self):
        """Get price for current route and bus type"""
        route = self.route_var.get()[0]
        bus_type = self.bus_type_var.get()
        
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT price FROM route_prices WHERE route=? AND bus_type=?', (route, bus_type))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0.0
    
    def update_price_display(self):
        """Update total price display"""
        price_per_seat = self.get_seat_price()
        total = price_per_seat * len(self.selected)
        
        self.price_label.config(
            text=f"Total: Rs. {total:.2f} ({len(self.selected)} seat{'s' if len(self.selected) != 1 else ''})"
        )
    
    def is_booked(self, seat):
        """Check if seat is already booked"""
        bookings = self.get_current_bookings()
        return any(b['seat'] == seat for b in bookings)
    
    def get_current_bookings(self):
        """Get bookings for current route/date/time"""
        route = self.route_var.get()[0]
        date = self.date_picker.get()
        time = self.time_var.get()
        bus_type = self.bus_type_var.get()
        
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''SELECT ticket_id, seat, passenger_name, phone, price, created_at 
                         FROM bookings WHERE route=? AND date=? AND time=? AND bus_type=? AND status='active'
                         ORDER BY created_at DESC''', (route, date, time, bus_type))
        results = cursor.fetchall()
        conn.close()
        
        bookings = []
        for r in results:
            bookings.append({
                'ticket': r[0],
                'seat': r[1],
                'name': r[2],
                'phone': r[3],
                'price': r[4],
                'created': r[5]
            })
        return bookings
    
    def render_booked_list(self):
        """Render list of current bookings"""
        self.booked_listbox.config(state=tk.NORMAL)
        self.booked_listbox.delete(1.0, tk.END)
        
        bookings = self.get_current_bookings()
        self.count_label.config(text=f"{len(bookings)} seat{'s' if len(bookings) != 1 else ''} booked")
        
        if not bookings:
            self.booked_listbox.insert(tk.END, "No bookings for this route/date/time")
        else:
            for b in bookings:
                self.booked_listbox.insert(tk.END,
                    f"🎫 {b['seat']} — {b['name']}\n"
                    f"   Rs. {b['price']:.2f} | #{b['ticket']}\n"
                    f"{'─' * 35}\n")
        
        self.booked_listbox.config(state=tk.DISABLED)
    
    def on_selection_change(self):
        """Handle route/date/time selection change"""
        self.update_time_dropdown()  # Update available times
        self.render_seats()
        self.render_booked_list()
        self.selected.clear()
        self.update_price_display()
    
    def on_bus_type_change(self):
        """Handle bus type change"""
        if self.bus_type_var.get() == "government":
            result = messagebox.askyesno("Government Bus Booking", 
                                        "You will be redirected to SLTB official website (eseat.lk) for government bus bookings.\n\nContinue?")
            if result:
                webbrowser.open("https://sltb.eseat.lk/")
            self.bus_type_var.set("private")
        else:
            self.on_selection_change()
    
    def clear_selection(self):
        """Clear seat selection"""
        self.selected.clear()
        for seat, btn in self.seat_buttons.items():
            self.update_seat_appearance(seat, btn)
        self.update_price_display()
    
    def generate_ticket_id(self):
        """Generate unique ticket ID"""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    def book_selected(self, payment_callback):
        """Process booking for selected seats with time validation"""
        # Validate time slot before booking
        date_str = self.date_picker.get()
        time_str = self.time_var.get()
        is_valid, message = self.is_time_slot_valid(date_str, time_str)
        
        if not is_valid:
            messagebox.showerror("Invalid Time Slot", 
                               f"Cannot book this time slot.\n\n{message}")
            return None
        
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        
        # Validation
        if not self.selected:
            messagebox.showwarning("No Selection", "Please select at least one seat")
            return
        
        if not name:
            messagebox.showwarning("Missing Info", "Please enter passenger name")
            return
        
        if not phone:
            messagebox.showwarning("Missing Info", "Please enter phone number")
            return
        
        if not re.match(r'^\+94\d{9}', phone):
            messagebox.showwarning("Invalid", "Phone format: +94XXXXXXXXX")
            return
        
        if email and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+', email):
            messagebox.showwarning("Invalid", "Invalid email format")
            return
        
        price_per_seat = self.get_seat_price()
        total_price = price_per_seat * len(self.selected)
        
        # Confirm booking
        confirm = messagebox.askyesno("Confirm Booking",
            f"Seats: {', '.join(sorted(self.selected))}\n"
            f"Passenger: {name}\n"
            f"Phone: {phone}\n"
            f"Total Amount: Rs. {total_price:.2f}\n\n"
            f"Proceed to payment?")
        
        if not confirm:
            return
        
        # Process payment using callback
        if not payment_callback(total_price):
            messagebox.showinfo("Cancelled", "Payment cancelled. Booking not confirmed.")
            return
        
        # Save bookings
        route = self.route_var.get()[0]
        date = date_str
        time = time_str
        bus_type = self.bus_type_var.get()
        
        booked_tickets = []
        conn = self.db_manager.get_connection()
        cursor = conn.cursor()
        
        for seat in self.selected:
            # Double check availability and time validity
            cursor.execute('''SELECT id FROM bookings 
                            WHERE route=? AND date=? AND time=? AND bus_type=? AND seat=? AND status='active' ''',
                          (route, date, time, bus_type, seat))
            if cursor.fetchone():
                messagebox.showwarning("Seat Taken", f"Seat {seat} was just booked by another user")
                continue
            
            ticket_id = self.generate_ticket_id()
            
            cursor.execute('''INSERT INTO bookings 
                            (ticket_id, user_id, route, bus_type, date, time, seat, passenger_name, phone, email, price)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                          (ticket_id, self.user_id, route, bus_type, date, time, seat, name, phone, email, price_per_seat))
            
            booked_tickets.append({
                'ticket': ticket_id,
                'seat': seat,
                'name': name,
                'phone': phone,
                'email': email,
                'route': self.route_var.get(),
                'bus_type': bus_type,
                'date': date,
                'time': time,
                'price': price_per_seat
            })
        
        conn.commit()
        conn.close()
        
        # Clear form
        self.selected.clear()
        self.render_seats()
        self.render_booked_list()
        self.update_price_display()
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        
        if booked_tickets:
            messagebox.showinfo("Success", 
                f"✅ Successfully booked {len(booked_tickets)} seat(s)!\n\n"
                f"Confirmation email/SMS will be sent to your registered contact.")
            return booked_tickets
        
        return None