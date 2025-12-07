import mysql.connector
from mysql.connector import Error
from datetime import datetime
import os
from contextlib import contextmanager

# MySQL connection configuration - use environment variables
CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'root'),
    'database': os.getenv('DB_NAME', 'payroll')
}

@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = None
    try:
        conn = mysql.connector.connect(**CONFIG)
        yield conn
    except Error as e:
        if conn:
            conn.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        if conn and conn.is_connected():
            conn.close()



def init_db():
    """Initialize the database: create 'payroll' DB and tables if they don't exist."""
    # First, connect without database to create it if needed
    try:
        temp_config = CONFIG.copy()
        temp_config.pop('database', None)
        temp_conn = mysql.connector.connect(**temp_config)
        temp_cursor = temp_conn.cursor()
        temp_cursor.execute("CREATE DATABASE IF NOT EXISTS payroll")
        temp_cursor.close()
        temp_conn.close()
    except Error as e:
        print(f"Error creating database: {e}")
        return

    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Employees table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                salary DECIMAL(10,2) NOT NULL,
                hire_date DATE NOT NULL
            )
        ''')
        
        # Payroll table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payroll (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                period VARCHAR(20) NOT NULL,
                gross DECIMAL(10,2) NOT NULL,
                deductions DECIMAL(10,2) NOT NULL,
                net DECIMAL(10,2) NOT NULL,
                created_date DATETIME NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees (id)
            )
        ''')

        # Leaves table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaves (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                type VARCHAR(50) NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                created_date DATETIME NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees (id)
            )
        ''')

        # Performance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
                review_date DATE NOT NULL,
                notes TEXT,
                created_date DATETIME NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees (id)
            )
        ''')
        
        conn.commit()

def add_employee(name, salary, hire_date):
    """Add a new employee to the database."""
    if not name or salary <= 0:
        raise ValueError("Invalid employee data")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO employees (name, salary, hire_date) VALUES (%s, %s, %s)',
                       (name, salary, hire_date))
        conn.commit()
        return cursor.lastrowid

def get_employees():
    """Retrieve all employees."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, salary, hire_date FROM employees')
        return cursor.fetchall()

def calculate_payroll(employee_id, period):
    """Calculate payroll: gross = salary, deductions = 10% tax, net = gross - deductions."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT salary FROM employees WHERE id = %s', (employee_id,))
        result = cursor.fetchone()
        
        if result:
            gross = float(result[0])  # Convert Decimal to float
            deductions = gross * 0.10  # 10% tax
            net = gross - deductions
            return gross, deductions, net
        return None, None, None

def add_payroll_record(employee_id, period, gross, deductions, net):
    """Add a payroll record."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        created_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('''
            INSERT INTO payroll (employee_id, period, gross, deductions, net, created_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (employee_id, period, gross, deductions, net, created_date))
        conn.commit()

def get_payslips():
    """Retrieve all payslips with employee names."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.id, e.name, p.period, p.gross, p.deductions, p.net, p.created_date, p.employee_id
            FROM payroll p
            JOIN employees e ON p.employee_id = e.id
            ORDER BY p.created_date DESC
        ''')
        return cursor.fetchall()

def add_leave_request(employee_id, leave_type, start_date, end_date):
    """Add a leave request."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        created_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('''
            INSERT INTO leaves (employee_id, type, start_date, end_date, status, created_date)
            VALUES (%s, %s, %s, %s, 'pending', %s)
        ''', (employee_id, leave_type, start_date, end_date, created_date))
        conn.commit()
        return cursor.lastrowid

def get_employee_leaves(employee_id):
    """Retrieve leaves for a specific employee."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, type, start_date, end_date, status, created_date
            FROM leaves WHERE employee_id = %s
            ORDER BY created_date DESC
        ''', (employee_id,))
        return cursor.fetchall()

def get_pending_leaves():
    """Retrieve all pending leaves with employee names."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT l.id, e.name, l.type, l.start_date, l.end_date, l.created_date
            FROM leaves l
            JOIN employees e ON l.employee_id = e.id
            WHERE l.status = 'pending'
            ORDER BY l.created_date DESC
        ''')
        return cursor.fetchall()

def approve_leave(leave_id, status='approved'):
    """Update leave status."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE leaves SET status = %s WHERE id = %s', (status, leave_id))
        conn.commit()
        return cursor.rowcount > 0

def add_performance_review(employee_id, rating, review_date, notes):
    """Add a performance review."""
    if not (1 <= rating <= 5):
        raise ValueError("Rating must be between 1 and 5")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        created_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute('''
            INSERT INTO performance (employee_id, rating, review_date, notes, created_date)
            VALUES (%s, %s, %s, %s, %s)
        ''', (employee_id, rating, review_date, notes, created_date))
        conn.commit()
        return cursor.lastrowid

def get_employee_performance(employee_id):
    """Retrieve performance reviews for a specific employee."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, rating, review_date, notes, created_date
            FROM performance WHERE employee_id = %s
            ORDER BY created_date DESC
        ''', (employee_id,))
        return cursor.fetchall()

def get_all_performance():
    """Retrieve all performance reviews with employee names."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.id, e.name, p.rating, p.review_date, p.notes, p.created_date
            FROM performance p
            JOIN employees e ON p.employee_id = e.id
            ORDER BY p.created_date DESC
        ''')
        return cursor.fetchall()

def get_compliance_report():
    """Get compliance totals: total gross, total deductions, total net."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT SUM(gross), SUM(deductions), SUM(net)
            FROM payroll
        ''')
        result = cursor.fetchone()
        
        if result:
            total_gross = result[0] or 0
            total_deductions = result[1] or 0
            total_net = result[2] or 0
            return total_gross, total_deductions, total_net
        return 0, 0, 0
