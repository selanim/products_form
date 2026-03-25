import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
import json

class ShopInfoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Shop Management System - Product Form Generator")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Center the window
        self.center_window()
        
        # Variables to store shop data
        self.shop_data = {
            'shop_name': tk.StringVar(),
            'address': tk.StringVar(),
            'phone': tk.StringVar(),
            'email': tk.StringVar(),
            'tin_number': tk.StringVar(),
            'manager_name': tk.StringVar()
        }
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_shop_info_tab()
        self.create_products_tab()
        self.create_settings_tab()
        
        # Load saved data
        self.load_shop_data()
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = 900
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_shop_info_tab(self):
        """Create the shop information tab (first page)"""
        shop_frame = tk.Frame(self.notebook, bg='#f0f0f0')
        self.notebook.add(shop_frame, text="Shop Information")
        
        # Title
        title_label = tk.Label(shop_frame, text="SHOP INFORMATION", 
                               font=('Arial', 20, 'bold'), 
                               bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=20)
        
        # Main frame for inputs
        input_frame = tk.Frame(shop_frame, bg='white', relief='ridge', bd=2)
        input_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Shop information fields
        fields = [
            ("Shop Name:", "shop_name", 0),
            ("Address:", "address", 1),
            ("Phone Number:", "phone", 2),
            ("Email:", "email", 3),
            ("TIN Number:", "tin_number", 4),
            ("Manager Name:", "manager_name", 5)
        ]
        
        self.shop_entries = {}
        for label, key, row in fields:
            tk.Label(input_frame, text=label, font=('Arial', 11, 'bold'), 
                    bg='white', fg='#34495e').grid(row=row, column=0, sticky='w', padx=20, pady=12)
            entry = tk.Entry(input_frame, textvariable=self.shop_data[key], 
                           font=('Arial', 11), width=40, relief='solid', bd=1)
            entry.grid(row=row, column=1, padx=20, pady=12, sticky='w')
            self.shop_entries[key] = entry
        
        # Buttons frame
        button_frame = tk.Frame(input_frame, bg='white')
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        save_btn = tk.Button(button_frame, text="Save Shop Information", 
                            command=self.save_shop_data,
                            bg='#27ae60', fg='white', font=('Arial', 11, 'bold'),
                            padx=20, pady=8, cursor='hand2')
        save_btn.pack(side='left', padx=10)
        
        clear_btn = tk.Button(button_frame, text="Clear Information", 
                             command=self.clear_shop_data,
                             bg='#e74c3c', fg='white', font=('Arial', 11, 'bold'),
                             padx=20, pady=8, cursor='hand2')
        clear_btn.pack(side='left', padx=10)
        
    def create_products_tab(self):
        """Create the products generation tab"""
        products_frame = tk.Frame(self.notebook, bg='#f0f0f0')
        self.notebook.add(products_frame, text="Products")
        
        # Title
        title_label = tk.Label(products_frame, text="PRODUCT FORM GENERATOR", 
                              font=('Arial', 18, 'bold'), 
                              bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=20)
        
        # Input frame
        input_frame = tk.Frame(products_frame, bg='white', relief='ridge', bd=2)
        input_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Product number range
        range_frame = tk.Frame(input_frame, bg='white')
        range_frame.pack(pady=30)
        
        tk.Label(range_frame, text="Start Product Number:", 
                font=('Arial', 11), bg='white').grid(row=0, column=0, padx=10, pady=10)
        self.start_entry = tk.Entry(range_frame, font=('Arial', 11), width=15, relief='solid', bd=1)
        self.start_entry.grid(row=0, column=1, padx=10, pady=10)
        self.start_entry.insert(0, "1")
        
        tk.Label(range_frame, text="End Product Number:", 
                font=('Arial', 11), bg='white').grid(row=0, column=2, padx=10, pady=10)
        self.end_entry = tk.Entry(range_frame, font=('Arial', 11), width=15, relief='solid', bd=1)
        self.end_entry.grid(row=0, column=3, padx=10, pady=10)
        self.end_entry.insert(0, "20")
        
        # Page type selection
        page_frame = tk.Frame(input_frame, bg='white')
        page_frame.pack(pady=20)
        
        tk.Label(page_frame, text="Page Type:", 
                font=('Arial', 11), bg='white').pack(side='left', padx=10)
        self.page_var = tk.StringVar(value="first_page")
        page_combo = ttk.Combobox(page_frame, textvariable=self.page_var, 
                                  values=["first_page", "products_only"],
                                  state="readonly", width=20)
        page_combo.pack(side='left', padx=10)
        
        # Preview button
        preview_btn = tk.Button(input_frame, text="Show Preview", 
                               command=self.preview_products,
                               bg='#3498db', fg='white', font=('Arial', 11, 'bold'),
                               padx=20, pady=10, cursor='hand2')
        preview_btn.pack(pady=20)
        
        # Generate button
        generate_btn = tk.Button(input_frame, text="Generate PDF", 
                                command=self.generate_pdf,
                                bg='#27ae60', fg='white', font=('Arial', 11, 'bold'),
                                padx=30, pady=12, cursor='hand2')
        generate_btn.pack(pady=20)
        
        # Preview area
        preview_frame = tk.Frame(input_frame, bg='#ecf0f1', relief='sunken', bd=1)
        preview_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        tk.Label(preview_frame, text="Product Preview:", 
                font=('Arial', 10, 'bold'), bg='#ecf0f1').pack(anchor='w', padx=10, pady=5)
        
        self.preview_text = tk.Text(preview_frame, height=8, width=60, font=('Arial', 9))
        self.preview_text.pack(padx=10, pady=10, fill='both', expand=True)
        
    def create_settings_tab(self):
        """Create settings tab with additional options"""
        settings_frame = tk.Frame(self.notebook, bg='#f0f0f0')
        self.notebook.add(settings_frame, text="Settings")
        
        # Title
        title_label = tk.Label(settings_frame, text="SYSTEM SETTINGS", 
                              font=('Arial', 18, 'bold'), 
                              bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=20)
        
        # Settings frame
        options_frame = tk.Frame(settings_frame, bg='white', relief='ridge', bd=2)
        options_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Default values
        default_frame = tk.Frame(options_frame, bg='white')
        default_frame.pack(pady=20, padx=20, fill='x')
        
        tk.Label(default_frame, text="Default Start Number:", 
                font=('Arial', 11), bg='white').pack(anchor='w')
        self.default_start = tk.Entry(default_frame, font=('Arial', 11), width=20)
        self.default_start.insert(0, "1")
        self.default_start.pack(anchor='w', pady=5)
        
        tk.Label(default_frame, text="Default End Number:", 
                font=('Arial', 11), bg='white').pack(anchor='w')
        self.default_end = tk.Entry(default_frame, font=('Arial', 11), width=20)
        self.default_end.insert(0, "20")
        self.default_end.pack(anchor='w', pady=5)
        
        # Save settings button
        save_settings_btn = tk.Button(options_frame, text="Save Settings", 
                                     command=self.save_settings,
                                     bg='#27ae60', fg='white', font=('Arial', 11, 'bold'),
                                     padx=20, pady=10, cursor='hand2')
        save_settings_btn.pack(pady=20)
        
        # About section
        about_frame = tk.Frame(options_frame, bg='white', relief='groove', bd=1)
        about_frame.pack(pady=20, padx=20, fill='x')
        
        tk.Label(about_frame, text="About:", 
                font=('Arial', 12, 'bold'), bg='white').pack(anchor='w', padx=10, pady=5)
        tk.Label(about_frame, text="Version: 1.0\nDeveloped for shop product management and form generation", 
                font=('Arial', 10), bg='white', justify='left').pack(anchor='w', padx=10, pady=5)
        
    def save_shop_data(self):
        """Save shop data to file"""
        try:
            data = {key: var.get() for key, var in self.shop_data.items()}
            with open('shop_data.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Success", "Shop information saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
    
    def load_shop_data(self):
        """Load saved shop data from file"""
        try:
            if os.path.exists('shop_data.json'):
                with open('shop_data.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key, value in data.items():
                        if key in self.shop_data:
                            self.shop_data[key].set(value)
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def clear_shop_data(self):
        """Clear all shop data fields"""
        for var in self.shop_data.values():
            var.set("")
        messagebox.showinfo("Info", "All shop information has been cleared!")
    
    def preview_products(self):
        """Show product preview"""
        try:
            start_product = int(self.start_entry.get())
            end_product = int(self.end_entry.get())
            
            if start_product > end_product:
                messagebox.showerror("Error", "Start number cannot be greater than end number!")
                return
            
            preview_text = f"Product Summary:\n\n"
            preview_text += f"Start Number: {start_product}\n"
            preview_text += f"End Number: {end_product}\n"
            preview_text += f"Total Products: {end_product - start_product + 1}\n"
            preview_text += f"Page Type: {'First Page (with shop info)' if self.page_var.get() == 'first_page' else 'Products Only'}\n\n"
            preview_text += "Product Numbers:\n"
            
            for i in range(start_product, end_product + 1):
                preview_text += f"Product #{i}\n"
                if i % 10 == 0 and i != end_product:
                    preview_text += "---\n"
                    
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, preview_text)
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
    
    def save_settings(self):
        """Save default settings"""
        try:
            start = int(self.default_start.get())
            end = int(self.default_end.get())
            
            settings = {
                'default_start': start,
                'default_end': end
            }
            
            with open('settings.json', 'w') as f:
                json.dump(settings, f)
            
            self.start_entry.delete(0, tk.END)
            self.start_entry.insert(0, str(start))
            self.end_entry.delete(0, tk.END)
            self.end_entry.insert(0, str(end))
            
            messagebox.showinfo("Success", "Settings saved successfully!")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
    
    def generate_pdf(self):
        """Generate PDF with shop information and products"""
        try:
            start_product = int(self.start_entry.get())
            end_product = int(self.end_entry.get())
            page_type = self.page_var.get()
            
            if start_product > end_product:
                messagebox.showerror("Error", "Start number cannot be greater than end number!")
                return
            
            output_dir = filedialog.askdirectory(title="Select PDF Output Folder")
            if not output_dir:
                return
            
            pdf_path = self.create_pdf(start_product, end_product, page_type, output_dir)
            messagebox.showinfo("Success", f"PDF created successfully!\nLocation: {pdf_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create PDF: {str(e)}")
    
    def create_pdf(self, start_product, end_product, page_type, output_dir):
        """Create the PDF document"""
        styles = getSampleStyleSheet()
        elements = []
        
        full_width = A4[0] - 40
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            alignment=1  # Center alignment
        )
        elements.append(Paragraph("PRODUCT REGISTRATION FORM", title_style))
        elements.append(Spacer(1, 15))
        
        # Shop information (only for first page)
        if page_type == "first_page":
            shop_info = [
                ["SHOP NAME:", self.shop_data['shop_name'].get() or "_________________"],
                ["ADDRESS:", self.shop_data['address'].get() or "_________________"],
                ["PHONE:", self.shop_data['phone'].get() or "_________________"],
                ["EMAIL:", self.shop_data['email'].get() or "_________________"],
                ["TIN NUMBER:", self.shop_data['tin_number'].get() or "_________________"],
                ["MANAGER:", self.shop_data['manager_name'].get() or "_________________"],
            ]
            
            shop_table = Table(shop_info, colWidths=[120, full_width - 120])
            shop_table.setStyle(TableStyle([
                ('GRID', (0,0), (-1,-1), 1, colors.black),
                ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0,0), (0,-1), colors.white),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('PADDING', (0,0), (-1,-1), 8),
                ('FONTSIZE', (0,0), (-1,-1), 10),
            ]))
            elements.append(shop_table)
            elements.append(Spacer(1, 20))
            
            # Date and time
            date_style = ParagraphStyle(
                'DateStyle',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.grey,
                alignment=2  # Right alignment
            )
            current_time = datetime.now().strftime("%d/%m/%Y %H:%M")
            elements.append(Paragraph(f"Date: {current_time}", date_style))
            elements.append(Spacer(1, 10))
        
        # Product table
        data = [["No.", "PRODUCT NAME", "COST PRICE", "SELLING PRICE", "QUANTITY"]]
        for i in range(start_product, end_product + 1):
            data.append([str(i), "", "", "", ""])
        
        table = Table(data, colWidths=[
            full_width * 0.1,
            full_width * 0.4,
            full_width * 0.15,
            full_width * 0.15,
            full_width * 0.2
        ], repeatRows=1)
        
        table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 8),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        # Footer
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=1
        )
        elements.append(Paragraph("_______________________________", footer_style))
        elements.append(Paragraph("Manager / Authorized Signature", footer_style))
        
        # Build PDF
        today_str = datetime.now().strftime("%d%m%Y_%H%M%S")
        filename = f"products_{start_product}_to_{end_product}_{today_str}.pdf"
        doc_path = os.path.join(output_dir, filename)
        
        doc = SimpleDocTemplate(doc_path, pagesize=A4,
                                leftMargin=20, rightMargin=20,
                                topMargin=30, bottomMargin=20)
        doc.build(elements)
        
        return doc_path

def main():
    root = tk.Tk()
    app = ShopInfoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()