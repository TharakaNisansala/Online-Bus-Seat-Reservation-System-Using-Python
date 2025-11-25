"""
Part 3: Payment Processing and Ticket Management Module
Member 3: Handles payment gateway, ticket generation, PDF creation, and QR codes
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import qrcode
from PIL import Image, ImageTk
import io
import sqlite3
from datetime import datetime

class PaymentManager:
    """Manages payment processing"""
    
    @staticmethod
    def process_payment(root, amount):
        """Show payment gateway and process payment"""
        payment_window = tk.Toplevel(root)
        payment_window.title("💳 Payment Gateway")
        payment_window.geometry("450x650")
        payment_window.configure(bg="white")
        payment_window.transient(root)
        payment_window.grab_set()
        
        frame = tk.Frame(payment_window, bg="white", padx=30, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="💳 Secure Payment Gateway", bg="white",
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        tk.Label(frame, text=f"Amount to Pay: Rs. {amount:.2f}", bg="white",
                font=("Arial", 14, "bold"), fg="#2b6cb0").pack(pady=10)
        
        tk.Label(frame, text="Select Payment Method:", bg="white",
                font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        payment_var = tk.StringVar(value="card")
        
        payment_methods = tk.Frame(frame, bg="white")
        payment_methods.pack(fill=tk.X, pady=5)
        
        tk.Radiobutton(payment_methods, text="💳 Credit/Debit Card", variable=payment_var, 
                      value="card", bg="white").pack(anchor=tk.W, pady=2)
        tk.Radiobutton(payment_methods, text="🅿️ PayPal", variable=payment_var, 
                      value="paypal", bg="white").pack(anchor=tk.W, pady=2)
        tk.Radiobutton(payment_methods, text="🏦 Bank Transfer", variable=payment_var, 
                      value="bank", bg="white").pack(anchor=tk.W, pady=2)
        
        details_frame = tk.Frame(frame, bg="#f0f9ff", relief=tk.RIDGE, bd=1, padx=15, pady=15)
        
        result = {'success': False}
        
        def show_payment_details():
            """Show payment form based on selected method"""
            method = payment_var.get()
            
            for widget in details_frame.winfo_children():
                widget.destroy()
            
            if method == "card":
                tk.Label(details_frame, text="Card Details", bg="#f0f9ff",
                        font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))
                
                tk.Label(details_frame, text="Card Number *", bg="#f0f9ff").pack(anchor=tk.W)
                card_number = tk.Entry(details_frame, font=("Arial", 10))
                card_number.pack(fill=tk.X, pady=(0, 10))
                card_number.insert(0, "1234 5678 9012 3456")
                
                exp_cvv_frame = tk.Frame(details_frame, bg="#f0f9ff")
                exp_cvv_frame.pack(fill=tk.X, pady=(0, 10))
                
                exp_frame = tk.Frame(exp_cvv_frame, bg="#f0f9ff")
                exp_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))
                tk.Label(exp_frame, text="Expiry Date (MM/YY) *", bg="#f0f9ff").pack(anchor=tk.W)
                expiry = tk.Entry(exp_frame, font=("Arial", 10))
                expiry.pack(fill=tk.X)
                expiry.insert(0, "12/25")
                
                cvv_frame = tk.Frame(exp_cvv_frame, bg="#f0f9ff")
                cvv_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))
                tk.Label(cvv_frame, text="CVV *", bg="#f0f9ff").pack(anchor=tk.W)
                cvv = tk.Entry(cvv_frame, show="*", font=("Arial", 10), width=8)
                cvv.pack(fill=tk.X)
                cvv.insert(0, "123")
                
                tk.Label(details_frame, text="Cardholder Name *", bg="#f0f9ff").pack(anchor=tk.W)
                card_name = tk.Entry(details_frame, font=("Arial", 10))
                card_name.pack(fill=tk.X, pady=(0, 5))
                card_name.insert(0, "JOHN DOE")
                
                result['card_number'] = card_number
                result['expiry'] = expiry
                result['cvv'] = cvv
                result['card_name'] = card_name
                
            elif method == "paypal":
                tk.Label(details_frame, text="PayPal Login", bg="#f0f9ff",
                        font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))
                
                tk.Label(details_frame, text="PayPal Email *", bg="#f0f9ff").pack(anchor=tk.W)
                paypal_email = tk.Entry(details_frame, font=("Arial", 10))
                paypal_email.pack(fill=tk.X, pady=(0, 10))
                paypal_email.insert(0, "user@paypal.com")
                
                tk.Label(details_frame, text="Password *", bg="#f0f9ff").pack(anchor=tk.W)
                paypal_pass = tk.Entry(details_frame, show="*", font=("Arial", 10))
                paypal_pass.pack(fill=tk.X)
                paypal_pass.insert(0, "password")
                
                result['paypal_email'] = paypal_email
                result['paypal_pass'] = paypal_pass
                
            else:  # bank transfer
                tk.Label(details_frame, text="Bank Transfer Details", bg="#f0f9ff",
                        font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))
                
                tk.Label(details_frame, text="Bank Name *", bg="#f0f9ff").pack(anchor=tk.W)
                bank_name = ttk.Combobox(details_frame, values=["Bank of Ceylon", "Commercial Bank", 
                                                                "Sampath Bank", "HNB", "NDB"], state="readonly")
                bank_name.pack(fill=tk.X, pady=(0, 10))
                bank_name.current(0)
                
                tk.Label(details_frame, text="Account Number *", bg="#f0f9ff").pack(anchor=tk.W)
                account_num = tk.Entry(details_frame, font=("Arial", 10))
                account_num.pack(fill=tk.X, pady=(0, 10))
                account_num.insert(0, "1234567890")
                
                tk.Label(details_frame, text="Account Holder Name *", bg="#f0f9ff").pack(anchor=tk.W)
                holder_name = tk.Entry(details_frame, font=("Arial", 10))
                holder_name.pack(fill=tk.X)
                holder_name.insert(0, "John Doe")
                
                result['bank_name'] = bank_name
                result['account_num'] = account_num
                result['holder_name'] = holder_name
            
            details_frame.pack(fill=tk.X, pady=15)
        
        show_payment_details()
        
        for widget in payment_methods.winfo_children():
            if isinstance(widget, tk.Radiobutton):
                widget.config(command=show_payment_details)
        
        def validate_and_confirm():
            """Validate payment details and confirm"""
            method = payment_var.get()
            
            if method == "card":
                card_num = result['card_number'].get().strip().replace(" ", "")
                expiry = result['expiry'].get().strip()
                cvv_val = result['cvv'].get().strip()
                name = result['card_name'].get().strip()
                
                if not card_num or len(card_num) < 13:
                    messagebox.showerror("Error", "Invalid card number")
                    return
                if not re.match(r'^\d{2}/\d{2}', expiry):
                    messagebox.showerror("Error", "Invalid expiry date (MM/YY)")
                    return
                if not cvv_val or len(cvv_val) < 3:
                    messagebox.showerror("Error", "Invalid CVV")
                    return
                if not name:
                    messagebox.showerror("Error", "Enter cardholder name")
                    return
                    
            elif method == "paypal":
                email = result['paypal_email'].get().strip()
                password = result['paypal_pass'].get().strip()
                
                if not email or not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+', email):
                    messagebox.showerror("Error", "Invalid PayPal email")
                    return
                if not password:
                    messagebox.showerror("Error", "Enter PayPal password")
                    return
                    
            else:  # bank
                bank = result['bank_name'].get()
                account = result['account_num'].get().strip()
                holder = result['holder_name'].get().strip()
                
                if not bank:
                    messagebox.showerror("Error", "Select bank")
                    return
                if not account or len(account) < 8:
                    messagebox.showerror("Error", "Invalid account number")
                    return
                if not holder:
                    messagebox.showerror("Error", "Enter account holder name")
                    return
            
            messagebox.showinfo("Processing", "Processing payment...\nPlease wait.")
            result['success'] = True
            payment_window.destroy()
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💳 Pay Now", command=validate_and_confirm,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=30, pady=10).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Cancel", command=payment_window.destroy,
                 bg="white", fg="#e53e3e", font=("Arial", 11, "bold"),
                 padx=30, pady=10, relief=tk.SOLID, bd=1).pack(side=tk.LEFT, padx=5)
        
        payment_window.wait_window()
        return result['success']


class TicketManager:
    """Manages ticket display, PDF generation, and printing"""
    
    @staticmethod
    def show_ticket_details(root, tickets):
        """Display ticket details with QR codes"""
        ticket_window = tk.Toplevel(root)
        ticket_window.title("✅ Booking Confirmed")
        ticket_window.geometry("550x650")
        ticket_window.configure(bg="white")
        
        frame = tk.Frame(ticket_window, bg="white", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="✅ Booking Confirmed!", bg="white",
                font=("Arial", 18, "bold"), fg="#2b6cb0").pack(pady=(0, 20))
        
        canvas = tk.Canvas(frame, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for ticket in tickets:
            ticket_frame = tk.Frame(scrollable_frame, bg="#f0f9ff", relief=tk.RIDGE, bd=2, padx=15, pady=15)
            ticket_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(ticket_frame, text=f"🎫 Ticket #{ticket['ticket']}", bg="#f0f9ff",
                    font=("Arial", 12, "bold")).pack(anchor=tk.W)
            tk.Label(ticket_frame, text=f"Route: {ticket['route']}", bg="#f0f9ff").pack(anchor=tk.W)
            tk.Label(ticket_frame, text=f"Date: {ticket['date']} | Time: {ticket['time']}", bg="#f0f9ff").pack(anchor=tk.W)
            tk.Label(ticket_frame, text=f"Seat: {ticket['seat']}", bg="#f0f9ff",
                    font=("Arial", 11, "bold")).pack(anchor=tk.W)
            tk.Label(ticket_frame, text=f"Passenger: {ticket['name']}", bg="#f0f9ff").pack(anchor=tk.W)
            tk.Label(ticket_frame, text=f"Price: Rs. {ticket['price']:.2f}", bg="#f0f9ff",
                    fg="#2b6cb0", font=("Arial", 11, "bold")).pack(anchor=tk.W)
            
            # Generate QR code
            qr_data = f"Ticket:{ticket['ticket']}|Seat:{ticket['seat']}|Route:{ticket['route']}|Date:{ticket['date']}"
            qr = qrcode.QRCode(box_size=5, border=1)
            qr.add_data(qr_data)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            qr_img = qr_img.resize((100, 100))
            qr_photo = ImageTk.PhotoImage(qr_img)
            
            qr_label = tk.Label(ticket_frame, image=qr_photo, bg="#f0f9ff")
            qr_label.image = qr_photo
            qr_label.pack(pady=5)
            
            btn_container = tk.Frame(ticket_frame, bg="#f0f9ff")
            btn_container.pack(fill=tk.X, pady=(5, 0))
            
            tk.Button(btn_container, text="📥 Download PDF", 
                     command=lambda t=ticket: TicketManager.download_ticket_pdf(t),
                     bg="#2b6cb0", fg="white", font=("Arial", 9, "bold"),
                     padx=10, pady=5).pack(side=tk.LEFT, padx=2)
            
            tk.Button(btn_container, text="🖨️ Print", 
                     command=lambda t=ticket: TicketManager.print_ticket(t),
                     bg="white", fg="#2b6cb0", font=("Arial", 9, "bold"),
                     padx=10, pady=5, relief=tk.SOLID, bd=1).pack(side=tk.LEFT, padx=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Button(frame, text="Close", command=ticket_window.destroy,
                 bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                 padx=30, pady=10).pack(pady=(20, 0))
    
    @staticmethod
    def download_ticket_pdf(ticket):
        """Generate and save PDF ticket"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"ticket_{ticket['ticket']}.pdf")
        
        if not filepath:
            return
        
        c = canvas.Canvas(filepath, pagesize=letter)
        width, height = letter
        
        c.setFont("Helvetica-Bold", 20)
        c.drawString(100, height - 100, "Bus Reservation Ticket")
        
        c.setFont("Helvetica", 12)
        y = height - 150
        
        details = [
            f"Ticket ID: {ticket['ticket']}",
            f"Route: {ticket['route']}",
            f"Date: {ticket['date']} | Time: {ticket['time']}",
            f"Seat: {ticket['seat']}",
            f"Passenger: {ticket['name']}",
            f"Phone: {ticket['phone']}",
            f"Price: Rs. {ticket['price']:.2f}"
        ]
        
        for detail in details:
            c.drawString(100, y, detail)
            y -= 25
        
        # Add QR code
        qr_data = f"Ticket:{ticket['ticket']}|Seat:{ticket['seat']}|Route:{ticket['route']}|Date:{ticket['date']}"
        qr = qrcode.QRCode(box_size=10, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        qr_buffer = io.BytesIO()
        qr_img.save(qr_buffer, format='PNG')
        qr_buffer.seek(0)
        
        c.drawImage(qr_buffer, 100, y - 200, width=150, height=150)
        c.save()
        messagebox.showinfo("Success", f"Ticket saved to:\n{filepath}")
    
    @staticmethod
    def print_ticket(ticket):
        """Show print preview of ticket"""
        print_window = tk.Toplevel()
        print_window.title("🖨️ Print Preview")
        print_window.geometry("450x600")
        print_window.configure(bg="white")
        
        frame = tk.Frame(print_window, bg="white", padx=30, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="┌─────── BUS TICKET ───────┐", bg="white",
                font=("Courier", 14, "bold")).pack()
        
        details = f"""
Ticket: {ticket['ticket']}
Route: {ticket['route']}
Date: {ticket['date']}
Time: {ticket['time']}
Seat: {ticket['seat']}
Passenger: {ticket['name']}
Phone: {ticket['phone']}
Price: Rs. {ticket['price']:.2f}

Thank you for booking with us!
└──────────────────────────┘
        """
        
        tk.Label(frame, text=details, bg="white", font=("Courier", 10), justify=tk.LEFT).pack(pady=20)
        tk.Button(frame, text="Close", command=print_window.destroy,
                 bg="#2b6cb0", fg="white", padx=20, pady=10).pack()