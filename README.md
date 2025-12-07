# 💼 PayrollPro - Enterprise Management Suite

A comprehensive payroll management system built with Python and Tkinter.

## Features

- 👥 Employee Management
- 💰 Payroll Calculation
- 🏖️ Leave Management
- ⭐ Performance Reviews
- 🔐 Self-Service Portal
- 📊 Reports & Compliance

## Requirements

- Python 3.11+
- MySQL Server
- Required packages: `mysql-connector-python`, `tkcalendar`

## Installation

1. Install Python from [python.org](https://python.org)
2. Install MySQL Server
3. Clone/download this project
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Configure database:
   ```bash
   cp .env.example .env
   # Edit .env with your MySQL credentials
   ```

## Usage

Run the application:
```bash
python main_enhanced.py
```

## Database Configuration

Default settings (modify in `.env`):
- Host: localhost
- Port: 3306
- User: root
- Password: root
- Database: payroll

## License

MIT License