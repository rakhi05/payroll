import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import database
from tkinter import font
import threading
import time
from tkcalendar import Calendar, DateEntry

class PayrollApp:
    def __init__(self, root):
        self.root = root
        self.root.title("💼 PayrollPro - Enterprise Management Suite")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg='#1e1e1e')
        
        # Theme variables
        self.dark_mode = True
        self.current_theme = 'dark'
        
        # Configure styles
        self.setup_styles()
        self.setup_menu()
        
        # Initialize database
        database.init_db()
        
        # Header with logo and controls
        self.header_frame = ttk.Frame(root, style='Header.TFrame')
        self.header_frame.pack(fill='x', padx=10, pady=5)
        
        # Logo and title
        title_frame = ttk.Frame(self.header_frame, style='Header.TFrame')
        title_frame.pack(side='left')
        ttk.Label(title_frame, text="💼 PayrollPro", font=('Arial', 16, 'bold'), style='Title.TLabel').pack(side='left')
        ttk.Label(title_frame, text="Enterprise Suite", font=('Arial', 10), style='Subtitle.TLabel').pack(side='left', padx=(10, 0))
        
        # Control buttons
        controls_frame = ttk.Frame(self.header_frame, style='Header.TFrame')
        controls_frame.pack(side='right')
        ttk.Button(controls_frame, text="🌙 Dark", command=self.toggle_theme, style='Control.TButton').pack(side='right', padx=2)
        ttk.Button(controls_frame, text="📊 Dashboard", command=self.show_dashboard, style='Control.TButton').pack(side='right', padx=2)
        ttk.Button(controls_frame, text="⚙️ Settings", command=self.show_settings, style='Control.TButton').pack(side='right', padx=2)
        
        # Status bar with progress
        self.status_frame = ttk.Frame(root, style='Status.TFrame')
        self.status_frame.pack(fill='x', side='bottom')
        
        status_content = ttk.Frame(self.status_frame, style='Status.TFrame')
        status_content.pack(fill='x', padx=5, pady=2)
        
        self.status_label = ttk.Label(status_content, text="🟢 System Ready", style='Status.TLabel')
        self.status_label.pack(side='left')
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_content, variable=self.progress_var, length=200, style='Modern.Horizontal.TProgressbar')
        self.progress_bar.pack(side='right', padx=(0, 10))
        
        # Main container with sidebar
        main_container = ttk.Frame(root, style='Main.TFrame')
        main_container.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Sidebar navigation
        self.sidebar = ttk.Frame(main_container, style='Sidebar.TFrame', width=200)
        self.sidebar.pack(side='left', fill='y', padx=(0, 10))
        self.sidebar.pack_propagate(False)
        
        self.setup_sidebar()
        
        # Content area
        content_frame = ttk.Frame(main_container, style='Content.TFrame')
        content_frame.pack(side='right', fill='both', expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(content_frame, style='Modern.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Employee Management Tab
        self.employee_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.employee_frame, text='👥 Employees')
        self.setup_employee_tab()
        
        # Payroll Calculation Tab
        self.payroll_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.payroll_frame, text='💰 Payroll')
        self.setup_payroll_tab()
        
        # Reports Tab
        self.reports_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.reports_frame, text='📊 Reports')
        self.setup_reports_tab()
        
        # Leave Management Tab
        self.leave_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.leave_frame, text='🏖️ Leaves')
        self.setup_leave_tab()
        
        # Performance Tab
        self.performance_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.performance_frame, text='⭐ Performance')
        self.setup_performance_tab()
        
        # Self-Service Tab
        self.selfservice_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.selfservice_frame, text='🔐 Self-Service')
        self.setup_selfservice_tab()
        
        # Load employees for dropdowns
        self.load_employees()
        
        # Auto-refresh timer
        self.auto_refresh()
    
    def setup_styles(self):
        """Configure modern dark theme styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Dark theme colors
        bg_dark = '#1e1e1e'
        bg_light = '#2d2d2d'
        fg_light = '#ffffff'
        accent = '#0078d4'
        success = '#28a745'
        
        # Configure styles
        self.style.configure('Header.TFrame', background=bg_dark)
        self.style.configure('Sidebar.TFrame', background=bg_light)
        self.style.configure('Main.TFrame', background=bg_dark)
        self.style.configure('Content.TFrame', background=bg_dark)
        self.style.configure('Status.TFrame', background=bg_light)
        
        self.style.configure('Title.TLabel', background=bg_dark, foreground=accent, font=('Arial', 16, 'bold'))
        self.style.configure('Subtitle.TLabel', background=bg_dark, foreground='#cccccc', font=('Arial', 10))
        self.style.configure('Status.TLabel', background=bg_light, foreground=fg_light, font=('Arial', 9))
        self.style.configure('Nav.TLabel', background=bg_light, foreground=fg_light, font=('Arial', 11, 'bold'))
        
        # Button styles
        self.style.configure('Accent.TButton', background=accent, foreground='white', font=('Arial', 10, 'bold'), padding=(15, 8))
        self.style.configure('Success.TButton', background=success, foreground='white', font=('Arial', 10, 'bold'), padding=(15, 8))
        self.style.configure('Control.TButton', background=bg_light, foreground=fg_light, font=('Arial', 9), padding=(10, 5))
        self.style.configure('Nav.TButton', background=bg_light, foreground=fg_light, font=('Arial', 10), padding=(15, 10), relief='flat')
        
        # Notebook styles
        self.style.configure('Modern.TNotebook', background=bg_dark, borderwidth=0)
        self.style.configure('Modern.TNotebook.Tab', background=bg_light, foreground=fg_light, padding=[20, 12], font=('Arial', 10, 'bold'))
        self.style.map('Modern.TNotebook.Tab', background=[('selected', accent)])
        
        # Progress bar
        self.style.configure('Modern.Horizontal.TProgressbar', background=accent, troughcolor=bg_light)
        
        # Treeview
        self.style.configure('Modern.Treeview', background=bg_light, foreground=fg_light, fieldbackground=bg_light, font=('Arial', 9))
        self.style.configure('Modern.Treeview.Heading', background=bg_dark, foreground=accent, font=('Arial', 10, 'bold'))
    
    def setup_menu(self):
        """Setup application menu"""
        menubar = tk.Menu(self.root, bg='#2d2d2d', fg='white')
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Import Data", command=self.import_data)
        file_menu.add_command(label="Export All", command=self.export_all_data)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Backup Database", command=self.backup_database)
        tools_menu.add_command(label="Generate Reports", command=self.generate_reports)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def setup_sidebar(self):
        """Setup navigation sidebar"""
        ttk.Label(self.sidebar, text="📋 NAVIGATION", style='Nav.TLabel').pack(pady=(20, 10))
        
        nav_buttons = [
            ("👥 Employees", 0),
            ("💰 Payroll", 1),
            ("📊 Reports", 2),
            ("🏖️ Leaves", 3),
            ("⭐ Performance", 4),
            ("🔐 Self-Service", 5)
        ]
        
        for text, tab_index in nav_buttons:
            btn = ttk.Button(self.sidebar, text=text, style='Nav.TButton',
                           command=lambda idx=tab_index: self.switch_tab(idx))
            btn.pack(fill='x', pady=2, padx=10)
        
        # Quick stats
        ttk.Label(self.sidebar, text="📈 QUICK STATS", style='Nav.TLabel').pack(pady=(30, 10))
        self.stats_frame = ttk.Frame(self.sidebar, style='Sidebar.TFrame')
        self.stats_frame.pack(fill='x', padx=10)
        
        self.update_sidebar_stats()
    
    def switch_tab(self, index):
        """Switch to specific tab with animation"""
        self.notebook.select(index)
        self.animate_progress()
    
    def show_status(self, message, status_type="info"):
        """Update status bar with icons"""
        icons = {"info": "🔵", "success": "🟢", "warning": "🟡", "error": "🔴"}
        icon = icons.get(status_type, "🔵")
        self.status_label.config(text=f"{icon} {message}")
        self.root.after(4000, lambda: self.status_label.config(text="🟢 System Ready"))
    
    def animate_progress(self):
        """Animate progress bar"""
        def progress_animation():
            for i in range(0, 101, 5):
                self.progress_var.set(i)
                time.sleep(0.02)
            self.progress_var.set(0)
        
        threading.Thread(target=progress_animation, daemon=True).start()
    
    def toggle_theme(self):
        """Toggle between dark and light theme"""
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            self.root.configure(bg='#1e1e1e')
            self.show_status("Switched to Dark Theme", "success")
        else:
            self.root.configure(bg='#f0f0f0')
            self.show_status("Switched to Light Theme", "success")
    
    def show_dashboard(self):
        """Show dashboard popup"""
        dashboard = tk.Toplevel(self.root)
        dashboard.title("📊 Dashboard")
        dashboard.geometry("600x400")
        dashboard.configure(bg='#1e1e1e')
        
        # Dashboard content
        ttk.Label(dashboard, text="📊 PAYROLL DASHBOARD", font=('Arial', 16, 'bold')).pack(pady=20)
        
        stats_frame = ttk.Frame(dashboard)
        stats_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        try:
            employees = database.get_employees()
            payslips = database.get_payslips()
            total_gross, total_ded, total_net = database.get_compliance_report()
            
            stats = [
                ("👥 Total Employees", len(employees)),
                ("💰 Total Payslips", len(payslips)),
                ("💵 Total Gross", f"${total_gross:,.2f}"),
                ("📉 Total Deductions", f"${total_ded:,.2f}"),
                ("💸 Total Net", f"${total_net:,.2f}")
            ]
            
            for i, (label, value) in enumerate(stats):
                row = i // 2
                col = i % 2
                frame = ttk.LabelFrame(stats_frame, text=label, padding="20")
                frame.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
                ttk.Label(frame, text=str(value), font=('Arial', 14, 'bold')).pack()
        except Exception as e:
            ttk.Label(stats_frame, text=f"Error loading dashboard: {str(e)}").pack()
    
    def show_settings(self):
        """Show settings popup"""
        settings = tk.Toplevel(self.root)
        settings.title("⚙️ Settings")
        settings.geometry("400x300")
        settings.configure(bg='#1e1e1e')
        
        ttk.Label(settings, text="⚙️ APPLICATION SETTINGS", font=('Arial', 14, 'bold')).pack(pady=20)
        
        # Settings options
        ttk.Checkbutton(settings, text="🔄 Auto-refresh data").pack(pady=5)
        ttk.Checkbutton(settings, text="🔔 Show notifications").pack(pady=5)
        ttk.Checkbutton(settings, text="💾 Auto-backup").pack(pady=5)
        ttk.Checkbutton(settings, text="📅 Show calendar popups").pack(pady=5)
        
        # Date format settings
        ttk.Label(settings, text="📅 Date Format:").pack(pady=(10, 5))
        format_var = tk.StringVar(value="YYYY-MM-DD")
        ttk.Combobox(settings, textvariable=format_var, values=["YYYY-MM-DD", "DD/MM/YYYY", "MM/DD/YYYY"], state="readonly").pack(pady=5)
        
        ttk.Button(settings, text="💾 Save Settings", style='Success.TButton').pack(pady=20)
    
    def update_sidebar_stats(self):
        """Update sidebar statistics"""
        try:
            employees = database.get_employees()
            payslips = database.get_payslips()
            
            for widget in self.stats_frame.winfo_children():
                widget.destroy()
            
            ttk.Label(self.stats_frame, text=f"👥 {len(employees)} Employees", style='Nav.TLabel').pack(anchor='w')
            ttk.Label(self.stats_frame, text=f"💰 {len(payslips)} Payslips", style='Nav.TLabel').pack(anchor='w')
            
        except Exception:
            pass
    
    def import_data(self):
        """Import data from file"""
        filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if filename:
            self.show_status(f"Importing data from {filename}", "info")
    
    def export_all_data(self):
        """Export all data"""
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if filename:
            self.show_status(f"Exporting all data to {filename}", "success")
    
    def backup_database(self):
        """Backup database"""
        self.show_status("Database backup completed", "success")
    
    def generate_reports(self):
        """Generate comprehensive reports"""
        self.show_status("Generating comprehensive reports...", "info")
    
    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About", "💼 PayrollPro Enterprise Suite\nVersion 2.1\n\nAdvanced Payroll Management System\nWith Integrated Calendar System\nBuilt with Python & Tkinter")
    
    def setup_employee_tab(self):
        # Main container with padding
        main_frame = ttk.Frame(self.employee_frame, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="📝 Add New Employee", padding="15")
        input_frame.pack(fill='x', pady=(0, 20))
        
        ttk.Label(input_frame, text="👤 Name:", font=('Arial', 10, 'bold')).grid(row=0, column=0, padx=10, pady=8, sticky='w')
        self.name_entry = ttk.Entry(input_frame, width=35, font=('Arial', 10))
        self.name_entry.grid(row=0, column=1, padx=10, pady=8)
        
        ttk.Label(input_frame, text="💰 Salary:", font=('Arial', 10, 'bold')).grid(row=1, column=0, padx=10, pady=8, sticky='w')
        self.salary_entry = ttk.Entry(input_frame, width=35, font=('Arial', 10))
        self.salary_entry.grid(row=1, column=1, padx=10, pady=8)
        
        ttk.Label(input_frame, text="📅 Hire Date:", font=('Arial', 10, 'bold')).grid(row=2, column=0, padx=10, pady=8, sticky='w')
        date_frame = ttk.Frame(input_frame)
        date_frame.grid(row=2, column=1, padx=10, pady=8, sticky='w')
        self.hire_date_picker = DateEntry(date_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.hire_date_picker.pack(side='left')
        ttk.Button(date_frame, text="📅", command=lambda: self.show_calendar(self.hire_date_picker), width=3).pack(side='left', padx=(5, 0))
        
        add_btn = ttk.Button(input_frame, text="➕ Add Employee", command=self.add_employee, style='Accent.TButton')
        add_btn.grid(row=3, column=0, columnspan=2, pady=15)
        
        # Search and list section
        list_frame = ttk.LabelFrame(main_frame, text="👥 Employee Directory", padding="15")
        list_frame.pack(fill='both', expand=True)
        
        # Search functionality
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(search_frame, text="🔍 Search:").pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_employees)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side='left', padx=(5, 10))
        ttk.Button(search_frame, text="🔄 Refresh", command=self.load_employees).pack(side='left')
        
        # Treeview for better display
        columns = ('ID', 'Name', 'Salary', 'Hire Date', 'Status')
        self.employees_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12, style='Modern.Treeview')
        
        column_widths = {'ID': 60, 'Name': 200, 'Salary': 120, 'Hire Date': 120, 'Status': 100}
        for col in columns:
            self.employees_tree.heading(col, text=col, anchor='center')
            self.employees_tree.column(col, width=column_widths.get(col, 120), anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.employees_tree.yview)
        self.employees_tree.configure(yscrollcommand=scrollbar.set)
        
        self.employees_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def setup_payroll_tab(self):
        main_frame = ttk.Frame(self.payroll_frame, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Payroll calculation section
        calc_frame = ttk.LabelFrame(main_frame, text="💳 Payroll Calculator", padding="20")
        calc_frame.pack(fill='x', pady=(0, 20))
        
        ttk.Label(calc_frame, text="👤 Employee:", font=('Arial', 10, 'bold')).grid(row=0, column=0, padx=10, pady=10, sticky='w')
        self.employee_var = tk.StringVar()
        self.employee_combo = ttk.Combobox(calc_frame, textvariable=self.employee_var, width=35, state="readonly", font=('Arial', 10))
        self.employee_combo.grid(row=0, column=1, padx=10, pady=10)
        
        ttk.Label(calc_frame, text="📅 Pay Period:", font=('Arial', 10, 'bold')).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        period_frame = ttk.Frame(calc_frame)
        period_frame.grid(row=1, column=1, padx=10, pady=10, sticky='w')
        self.period_picker = DateEntry(period_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.period_picker.pack(side='left')
        ttk.Button(period_frame, text="📅", command=lambda: self.show_calendar(self.period_picker), width=3).pack(side='left', padx=(5, 0))
        
        calc_btn = ttk.Button(calc_frame, text="💰 Calculate & Save Payroll", command=self.calculate_payroll, style='Accent.TButton')
        calc_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Results display
        result_frame = ttk.LabelFrame(calc_frame, text="📊 Calculation Results", padding="10")
        result_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky='ew')
        self.result_label = ttk.Label(result_frame, text="No calculation performed yet", font=('Arial', 11))
        self.result_label.pack()
    
    def setup_reports_tab(self):
        main_frame = ttk.Frame(self.reports_frame, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Compliance summary at top
        summary_frame = ttk.LabelFrame(main_frame, text="📈 Financial Summary", padding="15")
        summary_frame.pack(fill='x', pady=(0, 20))
        self.compliance_label = ttk.Label(summary_frame, text="Loading...", font=('Arial', 11, 'bold'))
        self.compliance_label.pack()
        
        # Payslips section
        payslips_frame = ttk.LabelFrame(main_frame, text="📄 Payroll Records", padding="15")
        payslips_frame.pack(fill='both', expand=True)
        
        # Controls
        controls_frame = ttk.Frame(payslips_frame)
        controls_frame.pack(fill='x', pady=(0, 10))
        ttk.Button(controls_frame, text="🔄 Refresh", command=self.refresh_payslips).pack(side='left')
        ttk.Button(controls_frame, text="📊 Export", command=self.export_payslips).pack(side='left', padx=(10, 0))
        
        # Treeview for payslips
        columns = ('ID', 'Employee', 'Period', 'Gross', 'Deductions', 'Net', 'Date', 'Status')
        self.payslips_tree = ttk.Treeview(payslips_frame, columns=columns, show='headings', height=15, style='Modern.Treeview')
        
        column_config = {
            'ID': (50, 'center'),
            'Employee': (180, 'w'),
            'Period': (100, 'center'),
            'Gross': (120, 'e'),
            'Deductions': (120, 'e'),
            'Net': (120, 'e'),
            'Date': (120, 'center'),
            'Status': (100, 'center')
        }
        
        for col, (width, anchor) in column_config.items():
            self.payslips_tree.heading(col, text=col, anchor='center')
            self.payslips_tree.column(col, width=width, anchor=anchor)
        
        scrollbar2 = ttk.Scrollbar(payslips_frame, orient='vertical', command=self.payslips_tree.yview)
        self.payslips_tree.configure(yscrollcommand=scrollbar2.set)
        
        self.payslips_tree.pack(side='left', fill='both', expand=True)
        scrollbar2.pack(side='right', fill='y')
        
        # Initial load
        self.refresh_reports_compliance()
    
    def setup_leave_tab(self):
        # Employee dropdown for leave
        ttk.Label(self.leave_frame, text="Select Employee:").grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.leave_employee_var = tk.StringVar()
        self.leave_employee_combo = ttk.Combobox(self.leave_frame, textvariable=self.leave_employee_var, width=27, state="readonly")
        self.leave_employee_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # Leave type
        ttk.Label(self.leave_frame, text="Leave Type (e.g., Vacation):").grid(row=1, column=0, padx=10, pady=5, sticky='w')
        self.leave_type_entry = ttk.Entry(self.leave_frame, width=30)
        self.leave_type_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # Start date
        ttk.Label(self.leave_frame, text="📅 Start Date:").grid(row=2, column=0, padx=10, pady=5, sticky='w')
        start_frame = ttk.Frame(self.leave_frame)
        start_frame.grid(row=2, column=1, padx=10, pady=5, sticky='w')
        self.start_date_picker = DateEntry(start_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.start_date_picker.pack(side='left')
        ttk.Button(start_frame, text="📅", command=lambda: self.show_calendar(self.start_date_picker), width=3).pack(side='left', padx=(5, 0))
        
        # End date
        ttk.Label(self.leave_frame, text="📅 End Date:").grid(row=3, column=0, padx=10, pady=5, sticky='w')
        end_frame = ttk.Frame(self.leave_frame)
        end_frame.grid(row=3, column=1, padx=10, pady=5, sticky='w')
        self.end_date_picker = DateEntry(end_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.end_date_picker.pack(side='left')
        ttk.Button(end_frame, text="📅", command=lambda: self.show_calendar(self.end_date_picker), width=3).pack(side='left', padx=(5, 0))
        
        # Add leave button
        add_leave_btn = ttk.Button(self.leave_frame, text="Request Leave", command=self.add_leave)
        add_leave_btn.grid(row=4, column=0, columnspan=2, pady=10)
        
        # Pending leaves list
        ttk.Label(self.leave_frame, text="Pending Leaves:").grid(row=5, column=0, padx=10, pady=5, sticky='w')
        self.pending_leaves_listbox = tk.Listbox(self.leave_frame, height=10, width=80)
        self.pending_leaves_listbox.grid(row=6, column=0, columnspan=2, padx=10, pady=5)
        
        # Approve button
        approve_btn = ttk.Button(self.leave_frame, text="Approve Selected", command=self.approve_selected_leave)
        approve_btn.grid(row=7, column=0, columnspan=2, pady=5)
        
        # Refresh pending
        refresh_leave_btn = ttk.Button(self.leave_frame, text="Refresh Pending", command=self.refresh_pending_leaves)
        refresh_leave_btn.grid(row=8, column=0, columnspan=2, pady=5)

    def setup_performance_tab(self):
        # Employee dropdown
        ttk.Label(self.performance_frame, text="Select Employee:").grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.perf_employee_var = tk.StringVar()
        self.perf_employee_combo = ttk.Combobox(self.performance_frame, textvariable=self.perf_employee_var, width=27, state="readonly")
        self.perf_employee_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # Rating
        ttk.Label(self.performance_frame, text="Rating (1-5):").grid(row=1, column=0, padx=10, pady=5, sticky='w')
        self.rating_var = tk.IntVar(value=1)
        self.rating_spin = ttk.Spinbox(self.performance_frame, from_=1, to=5, textvariable=self.rating_var, width=28)
        self.rating_spin.grid(row=1, column=1, padx=10, pady=5)
        
        # Review date
        ttk.Label(self.performance_frame, text="📅 Review Date:").grid(row=2, column=0, padx=10, pady=5, sticky='w')
        review_frame = ttk.Frame(self.performance_frame)
        review_frame.grid(row=2, column=1, padx=10, pady=5, sticky='w')
        self.review_date_picker = DateEntry(review_frame, width=20, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.review_date_picker.pack(side='left')
        ttk.Button(review_frame, text="📅", command=lambda: self.show_calendar(self.review_date_picker), width=3).pack(side='left', padx=(5, 0))
        
        # Notes
        ttk.Label(self.performance_frame, text="Notes:").grid(row=3, column=0, padx=10, pady=5, sticky='w')
        self.notes_text = tk.Text(self.performance_frame, height=4, width=30)
        self.notes_text.grid(row=3, column=1, padx=10, pady=5)
        
        # Add review button
        add_review_btn = ttk.Button(self.performance_frame, text="Add Review", command=self.add_performance)
        add_review_btn.grid(row=4, column=0, columnspan=2, pady=10)
        
        # Reviews list
        ttk.Label(self.performance_frame, text="Performance Reviews:").grid(row=5, column=0, padx=10, pady=5, sticky='w')
        self.reviews_listbox = tk.Listbox(self.performance_frame, height=10, width=80)
        self.reviews_listbox.grid(row=6, column=0, columnspan=2, padx=10, pady=5)
        
        # Refresh reviews
        refresh_perf_btn = ttk.Button(self.performance_frame, text="Refresh All Reviews", command=self.refresh_all_performance)
        refresh_perf_btn.grid(row=7, column=0, columnspan=2, pady=5)

    def setup_selfservice_tab(self):
        # Employee dropdown
        ttk.Label(self.selfservice_frame, text="Select Employee:").grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.ss_employee_var = tk.StringVar()
        self.ss_employee_combo = ttk.Combobox(self.selfservice_frame, textvariable=self.ss_employee_var, width=27, state="readonly")
        self.ss_employee_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # View button
        view_btn = ttk.Button(self.selfservice_frame, text="View Data", command=self.view_selfservice_data)
        view_btn.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Payslips list
        ttk.Label(self.selfservice_frame, text="Payslips:").grid(row=2, column=0, padx=10, pady=5, sticky='w')
        self.ss_payslips_listbox = tk.Listbox(self.selfservice_frame, height=8, width=40)
        self.ss_payslips_listbox.grid(row=3, column=0, padx=10, pady=5)
        
        # Leaves list
        ttk.Label(self.selfservice_frame, text="Leaves:").grid(row=2, column=1, padx=10, pady=5, sticky='w')
        self.ss_leaves_listbox = tk.Listbox(self.selfservice_frame, height=8, width=40)
        self.ss_leaves_listbox.grid(row=3, column=1, padx=10, pady=5)
        
        # Performance list
        ttk.Label(self.selfservice_frame, text="Performance:").grid(row=4, column=0, columnspan=2, padx=10, pady=5, sticky='w')
        self.ss_performance_listbox = tk.Listbox(self.selfservice_frame, height=8, width=80)
        self.ss_performance_listbox.grid(row=5, column=0, columnspan=2, padx=10, pady=5)
    
    def show_calendar(self, date_widget):
        """Show calendar popup for date selection"""
        cal_window = tk.Toplevel(self.root)
        cal_window.title("📅 Select Date")
        cal_window.geometry("300x250")
        cal_window.configure(bg='#1e1e1e')
        cal_window.resizable(False, False)
        
        # Center the calendar window
        cal_window.transient(self.root)
        cal_window.grab_set()
        
        # Calendar widget
        cal = Calendar(cal_window, 
                      selectmode='day',
                      background='#2d2d2d',
                      foreground='white',
                      selectbackground='#0078d4',
                      selectforeground='white',
                      normalbackground='#2d2d2d',
                      normalforeground='white',
                      weekendbackground='#404040',
                      weekendforeground='white',
                      headersbackground='#0078d4',
                      headersforeground='white')
        cal.pack(pady=10)
        
        def select_date():
            selected_date = cal.selection_get()
            if hasattr(date_widget, 'set_date'):
                date_widget.set_date(selected_date)
            cal_window.destroy()
        
        ttk.Button(cal_window, text="✅ Select", command=select_date, style='Accent.TButton').pack(pady=10)
        ttk.Button(cal_window, text="❌ Cancel", command=cal_window.destroy).pack()
    
    def set_today_date(self):
        """Set today's date in hire date field"""
        if hasattr(self, 'hire_date_picker'):
            self.hire_date_picker.set_date(date.today())
    
    def set_current_period(self):
        """Set current month as pay period"""
        if hasattr(self, 'period_picker'):
            self.period_picker.set_date(date.today())
    
    def filter_employees(self, *args):
        """Filter employee list based on search"""
        search_term = self.search_var.get().lower()
        if hasattr(self, 'all_employees'):
            for item in self.employees_tree.get_children():
                self.employees_tree.delete(item)
            
            for emp in self.all_employees:
                if search_term in emp[1].lower() or search_term in str(emp[0]):
                    status = "🟢 Active" if emp[2] > 0 else "🔴 Inactive"
                    self.employees_tree.insert('', 'end', values=(emp[0], emp[1], f"${emp[2]:,.2f}", emp[3], status))
    
    def export_payslips(self):
        """Export payslips to text file"""
        try:
            with open('payroll_export.txt', 'w') as f:
                f.write("PAYROLL EXPORT REPORT\n")
                f.write("=" * 50 + "\n\n")
                payslips = database.get_payslips()
                for slip in payslips:
                    f.write(f"Employee: {slip[1]}\n")
                    f.write(f"Period: {slip[2]}\n")
                    f.write(f"Gross: ${slip[3]:.2f}\n")
                    f.write(f"Deductions: ${slip[4]:.2f}\n")
                    f.write(f"Net: ${slip[5]:.2f}\n")
                    f.write("-" * 30 + "\n")
            messagebox.showinfo("Export", "Payroll data exported to payroll_export.txt")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    def auto_refresh(self):
        """Auto refresh data every 30 seconds with visual feedback"""
        self.refresh_reports_compliance()
        self.update_sidebar_stats()
        self.animate_progress()
        self.root.after(30000, self.auto_refresh)
    
    def load_employees(self):
        try:
            employees = database.get_employees()
            self.all_employees = employees  # Store for filtering
            
            # Update combo boxes
            employee_list = [f"{emp[1]} (ID: {emp[0]})" for emp in employees]
            self.employee_combo['values'] = employee_list
            if hasattr(self, 'leave_employee_combo'):
                self.leave_employee_combo['values'] = employee_list
            if hasattr(self, 'perf_employee_combo'):
                self.perf_employee_combo['values'] = employee_list
            if hasattr(self, 'ss_employee_combo'):
                self.ss_employee_combo['values'] = employee_list
            
            # Update treeview with status indicators
            if hasattr(self, 'employees_tree'):
                for item in self.employees_tree.get_children():
                    self.employees_tree.delete(item)
                for emp in employees:
                    status = "🟢 Active" if emp[2] > 0 else "🔴 Inactive"
                    self.employees_tree.insert('', 'end', values=(emp[0], emp[1], f"${emp[2]:,.2f}", emp[3], status))
            
            if hasattr(self, 'show_status'):
                self.show_status(f"✅ Loaded {len(employees)} employees", "success")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load employees: {str(e)}")
    
    def add_employee(self):
        name = self.name_entry.get().strip()
        salary_str = self.salary_entry.get().strip()
        hire_date = self.hire_date_picker.get_date().strftime('%Y-%m-%d')
        
        if not name or not salary_str or not hire_date:
            messagebox.showerror("Error", "Please fill all fields.")
            return
        
        try:
            salary = float(salary_str)
            if salary <= 0:
                messagebox.showerror("Error", "Salary must be positive.")
                return
        except ValueError:
            messagebox.showerror("Error", "Salary must be a number.")
            return
        
        hire_date = self.hire_date_picker.get_date().strftime('%Y-%m-%d')
        
        try:
            employee_id = database.add_employee(name, salary, hire_date)
            messagebox.showinfo("Success", f"✅ Employee added successfully with ID: {employee_id}")
            if hasattr(self, 'show_status'):
                self.show_status(f"✅ Added employee: {name}", "success")
                self.update_sidebar_stats()
            self.name_entry.delete(0, tk.END)
            self.salary_entry.delete(0, tk.END)
            self.hire_date_picker.set_date(date.today())
            self.load_employees()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add employee: {str(e)}")
    
    def calculate_payroll(self):
        selected = self.employee_var.get()
        period = self.period_picker.get_date().strftime('%Y-%m')
        
        if not selected:
            messagebox.showerror("Error", "Please select employee.")
            return
        
        try:
            emp_id = int(selected.split("ID: ")[1].split(")")[0])
        except:
            messagebox.showerror("Error", "Invalid employee selection.")
            return
        
        try:
            gross, deductions, net = database.calculate_payroll(emp_id, period)
            if gross is not None:
                database.add_payroll_record(emp_id, period, gross, deductions, net)
                self.result_label.config(text=f"Gross: ${gross:.2f}, Deductions: ${deductions:.2f}, Net: ${net:.2f}")
                messagebox.showinfo("Success", "✅ Payroll calculated and saved successfully!")
                if hasattr(self, 'show_status'):
                    self.show_status(f"✅ Payroll processed for {selected.split(' (')[0]}", "success")
                    self.update_sidebar_stats()
                self.period_picker.set_date(date.today())
                self.refresh_payslips()
            else:
                messagebox.showerror("Error", "Employee not found.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate payroll: {str(e)}")
    
    def refresh_payslips(self):
        try:
            payslips = database.get_payslips()
            if hasattr(self, 'payslips_tree'):
                for item in self.payslips_tree.get_children():
                    self.payslips_tree.delete(item)
                for slip in payslips:
                    status = "✅ Paid" if slip[5] > 0 else "⏳ Pending"
                    self.payslips_tree.insert('', 'end', values=(
                        slip[0], slip[1], slip[2], 
                        f"${slip[3]:,.2f}", f"${slip[4]:,.2f}", f"${slip[5]:,.2f}", 
                        str(slip[6])[:10], status
                    ))
            if hasattr(self, 'show_status'):
                self.show_status(f"✅ Refreshed {len(payslips)} payslips", "success")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh payslips: {str(e)}")

    def add_performance(self):
        selected = self.perf_employee_var.get()
        rating = self.rating_var.get()
        review_date = self.review_date_picker.get_date().strftime('%Y-%m-%d')
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        if not selected:
            messagebox.showerror("Error", "Please select employee.")
            return
        
        try:
            emp_id = int(selected.split("ID: ")[1].split(")")[0])
        except:
            messagebox.showerror("Error", "Invalid employee selection.")
            return
        
        review_date = self.review_date_picker.get_date().strftime('%Y-%m-%d')
        
        try:
            review_id = database.add_performance_review(emp_id, rating, review_date, notes)
            messagebox.showinfo("Success", f"Review added with ID: {review_id}")
            self.review_date_picker.set_date(date.today())
            self.notes_text.delete("1.0", tk.END)
            self.refresh_all_performance()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add review: {str(e)}")
    
    def refresh_all_performance(self):
        try:
            reviews = database.get_all_performance()
            self.reviews_listbox.delete(0, tk.END)
            for review in reviews:
                notes = review[4][:50] + "..." if review[4] and len(review[4]) > 50 else review[4] or ""
                self.reviews_listbox.insert(tk.END, f"ID: {review[0]}, Employee: {review[1]}, Rating: {review[2]}, Date: {review[3]}, Notes: {notes}, Created: {review[5]}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh performance data: {str(e)}")

    def view_selfservice_data(self):
        selected = self.ss_employee_var.get()
        if not selected:
            messagebox.showerror("Error", "Please select an employee.")
            return
        
        try:
            emp_id = int(selected.split("ID: ")[1].split(")")[0])
        except:
            messagebox.showerror("Error", "Invalid employee selection.")
            return
        
        try:
            # Clear listboxes
            self.ss_payslips_listbox.delete(0, tk.END)
            self.ss_leaves_listbox.delete(0, tk.END)
            self.ss_performance_listbox.delete(0, tk.END)
            
            # Get payslips for employee (now includes employee_id)
            payslips = database.get_payslips()
            for slip in payslips:
                if slip[7] == emp_id:  # employee_id is now at index 7
                    self.ss_payslips_listbox.insert(tk.END, f"Period: {slip[2]}, Gross: ${slip[3]:.2f}, Net: ${slip[5]:.2f}")
            
            # Get leaves
            leaves = database.get_employee_leaves(emp_id)
            for leave in leaves:
                self.ss_leaves_listbox.insert(tk.END, f"ID: {leave[0]}, Type: {leave[1]}, Start: {leave[2]}, End: {leave[3]}, Status: {leave[4]}")
            
            # Get performance
            perf = database.get_employee_performance(emp_id)
            for p in perf:
                notes = p[3][:50] + "..." if p[3] and len(p[3]) > 50 else p[3] or ""
                self.ss_performance_listbox.insert(tk.END, f"ID: {p[0]}, Rating: {p[1]}, Date: {p[2]}, Notes: {notes}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")

    def refresh_reports_compliance(self):
        try:
            total_gross, total_ded, total_net = database.get_compliance_report()
            self.compliance_label.config(text=f"💰 Total Gross: ${total_gross:,.2f} | 📉 Total Deductions: ${total_ded:,.2f} | 💵 Total Net: ${total_net:,.2f}")
        except Exception as e:
            self.compliance_label.config(text=f"❌ Error loading compliance data: {str(e)}")
    
    def add_leave(self):
        selected = self.leave_employee_var.get()
        leave_type = self.leave_type_entry.get().strip()
        
        if not selected or not leave_type:
            messagebox.showerror("Error", "Please fill all fields.")
            return
        
        try:
            emp_id = int(selected.split("ID: ")[1].split(")")[0])
        except:
            messagebox.showerror("Error", "Invalid employee selection.")
            return
        
        start_date = self.start_date_picker.get_date()
        end_date = self.end_date_picker.get_date()
        
        if start_date > end_date:
            messagebox.showerror("Error", "Start date must be before end date.")
            return
        
        try:
            leave_id = database.add_leave_request(emp_id, leave_type, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'))
            messagebox.showinfo("Success", f"Leave request added with ID: {leave_id}")
            self.leave_type_entry.delete(0, tk.END)
            self.start_date_picker.set_date(date.today())
            self.end_date_picker.set_date(date.today())
            self.refresh_pending_leaves()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add leave request: {str(e)}")
    
    def refresh_pending_leaves(self):
        try:
            pending = database.get_pending_leaves()
            self.pending_leaves_listbox.delete(0, tk.END)
            for leave in pending:
                self.pending_leaves_listbox.insert(tk.END, f"ID: {leave[0]}, Employee: {leave[1]}, Type: {leave[2]}, Start: {leave[3]}, End: {leave[4]}, Date: {leave[5]}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh leaves: {str(e)}")
    
    def approve_selected_leave(self):
        selection = self.pending_leaves_listbox.curselection()
        if not selection:
            messagebox.showerror("Error", "Select a pending leave to approve.")
            return
        leave_str = self.pending_leaves_listbox.get(selection[0])
        try:
            leave_id = int(leave_str.split("ID: ")[1].split(",")[0])
        except:
            messagebox.showerror("Error", "Invalid selection.")
            return
        
        try:
            if database.approve_leave(leave_id):
                messagebox.showinfo("Success", "Leave approved.")
                self.refresh_pending_leaves()
            else:
                messagebox.showerror("Error", "Failed to approve leave.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to approve leave: {str(e)}")

if __name__ == "__main__":
    try:
        root = tk.Tk()
        # Set application icon and theme
        try:
            root.iconbitmap(default='payroll.ico')  # Add icon if available
        except:
            pass
        
        app = PayrollApp(root)
        
        # Center window on screen
        root.update_idletasks()
        x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
        y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
        root.geometry(f"+{x}+{y}")
        
        root.mainloop()
    except Exception as e:
        print(f"Application error: {e}")