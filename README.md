# Sentinel: Real-Time Log Analysis & Incident Monitoring System

A comprehensive full-stack application for monitoring log files in real-time, detecting errors, and managing incidents through a professional dashboard. Built with Java, Python, MySQL, FastAPI, and React to demonstrate multi-language proficiency and system integration skills.

## 🎯 Project Overview

Sentinel automatically monitors application logs, detects errors and warnings, stores them in a database, and provides a real-time dashboard for incident management. This project demonstrates:
- **Java**: Log generation and file I/O
- **Python**: Real-time log monitoring, parsing, and database operations
- **MySQL**: Relational database for incident persistence
- **FastAPI**: RESTful API for frontend integration
- **React**: Modern monitoring dashboard with real-time updates
- **AWS-Ready**: Email alerting (simulating AWS SNS)

## 🏗️ Architecture & Data Flow

### System Overview

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Java      │────▶│   Python    │────▶│   MySQL     │
│  Log Gen    │     │  Sentinel   │     │  Database   │
│   (Source)  │     │ (Processor) │     │ (Warehouse) │
└─────────────┘     └─────────────┘     └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │   FastAPI   │
                     │  (Gateway)  │
                     └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │   React     │
                     │(Control Ctr)│
                     └─────────────┘
```

### Detailed Data Flow

1. **Java Log Generator (Source)**
   - Simulates a live production application
   - Generates log entries every 5 seconds to `app.log`
   - Creates INFO, WARN, and ERROR level messages
   - Represents real application traffic

2. **Python Sentinel (Processor)**
   - Uses watchdog library for event-driven file monitoring
   - Detects new log lines in real-time
   - Parses log format: `[Timestamp] LEVEL: Message`
   - Filters for ERROR and WARN entries
   - Stores incidents in MySQL database
   - Sends email alerts for critical errors

3. **MySQL Database (Warehouse)**
   - Stores incidents with full lifecycle tracking
   - Fields: id, timestamp, log_level, message, status, resolved_at
   - Status workflow: Open → Resolved
   - Supports trend analysis and RCA (Root Cause Analysis)
   - Analytics queries for daily trends and frequent errors

4. **FastAPI (Gateway)**
   - RESTful API serving data to React frontend
   - Endpoints: /incidents, /stats, /analytics/*
   - Pydantic models for input validation
   - Automatic Swagger UI documentation at /docs
   - CORS enabled for React integration

5. **React Dashboard (Control Center)**
   - Real-time dashboard with 5-second auto-refresh
   - Displays summary statistics (Total, Open, Resolved, Recent)
   - Incident table with color-coded rows (ERROR=red, WARN=yellow)
   - Mark as Resolved button for ticketing workflow
   - Status indicator: Green (healthy) / Red (errors detected)

### Professional Features

- **Logging**: Python scripts use logging module (sentinel.log, api.log)
- **Environment Variables**: .env file for secure credential management
- **Input Validation**: Pydantic models ensure data integrity
- **Error Handling**: Try/except blocks prevent system crashes
- **Audit Trail**: Timestamp tracking for MTTR calculation

## 📋 Prerequisites

- **Java** (JDK 11 or higher)
- **Python** 3.8 or higher
- **MySQL** 8.0 or higher
- **Node.js** 16 or higher
- **npm** or **yarn**

## 🚀 Setup Instructions

### 1. Database Setup

```bash
# Start MySQL service
# On Windows: Start MySQL from Services or use XAMPP/WAMP

# Create database and tables
mysql -u root -p < database/schema.sql
```

Update MySQL password in:
- `python/sentinel.py` (line 20)
- `python/api.py` (line 20)

### 2. Python Dependencies

```bash
cd python
pip install -r requirements.txt
```

### 3. React Setup

```bash
cd react
npm install
```

### 4. Java Log Generator

```bash
cd java
javac LogGenerator.java
java LogGenerator
```

## 🎬 Running the System

Open **4 separate terminals**:

### Terminal 1: Java Log Generator
```bash
cd java
java LogGenerator
```
This generates fake logs every 5 seconds to `app.log`

### Terminal 2: Python Sentinel (Log Monitor)
```bash
cd python
python sentinel.py
```
This watches `app.log` for errors and stores them in MySQL

### Terminal 3: FastAPI Server
```bash
cd python
python api.py
```
This runs the API server on `http://localhost:8000`

### Terminal 4: React Dashboard
```bash
cd react
npm run dev
```
This opens the dashboard on `http://localhost:3000`

## 📊 Dashboard Features

### Summary Cards
- **Total Errors**: Count of all incidents in database
- **Open Incidents**: Currently unresolved issues
- **Resolved**: Fixed incidents count
- **Recent (10m)**: Errors in the last 10 minutes

### Status Indicator
- 🟢 **Green**: No errors in last 10 minutes (System Healthy)
- 🔴 **Red**: Errors detected recently

### Incidents Table
- Displays all log errors and warnings
- Shows log level, timestamp, message, and status
- **Mark as Resolved** button for ticketing functionality

## 🔧 Configuration

### Email Alerting (AWS SNS Simulation)

To enable email alerts for critical errors, update `python/alerting.py`:

```python
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',
    'sender_password': 'your_app_password',  # Use App Password
    'recipient_email': 'alert_recipient@gmail.com'
}
```

**For Gmail**: Generate an App Password at Google Account Settings → Security → App Passwords

Critical error keywords: `timeout`, `critical`, `crash`, `fatal`, `emergency`, `connection failed`, `database`, `authentication`, `security`

## ☁️ AWS Deployment Notes

### AWS RDS (Database)
- MySQL database can be hosted on AWS RDS
- Update `DB_CONFIG` in Python files with RDS endpoint
- Use AWS Security Groups to whitelist IP addresses

### AWS SNS (Notifications)
- Current email system simulates AWS SNS
- Replace `alerting.py` with AWS SNS SDK for production:
  ```python
  import boto3
  sns = boto3.client('sns', region_name='us-east-1')
  sns.publish(TopicArn='arn:aws:sns:...', Message='...')
  ```

### AWS EC2 (Application Hosting)
- Deploy Java, Python, and React components on EC2 instances
- Use Docker for containerization
- Set up load balancer for React frontend

## 📁 Project Structure

```
sentinel/
├── java/
│   └── LogGenerator.java          # Java log file generator
├── python/
│   ├── sentinel.py                 # Log monitoring script
│   ├── api.py                      # FastAPI REST API
│   ├── alerting.py                 # Email alerting module
│   └── requirements.txt            # Python dependencies
├── database/
│   └── schema.sql                  # MySQL database schema
├── react/
│   ├── src/
│   │   ├── App.jsx                 # Main dashboard component
│   │   ├── main.jsx                # React entry point
│   │   └── index.css               # Tailwind CSS
│   ├── package.json                # Node dependencies
│   ├── vite.config.js              # Vite configuration
│   └── tailwind.config.js          # Tailwind configuration
└── README.md                       # This file
```

## 🔍 API Endpoints

- `GET /` - API health check
- `GET /incidents` - Get all incidents (optional `?status=Open` filter)
- `GET /incidents/{id}` - Get specific incident
- `PUT /incidents/{id}` - Update incident status
- `GET /stats` - Get dashboard statistics

## 🎨 Technologies Used

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Log Generator | Java | Simulate application logs |
| Log Monitor | Python | Real-time file watching & parsing |
| Database | MySQL | Incident persistence |
| API | FastAPI | RESTful backend for React |
| Frontend | React + Vite | Modern dashboard UI |
| Styling | Tailwind CSS | Utility-first CSS |
| Icons | Lucide React | Beautiful icon set |
| HTTP Client | Axios | API requests |

## 🛠️ Troubleshooting

### MySQL Connection Error
- Verify MySQL service is running
- Check password in Python files
- Ensure database `sentinel_db` exists

### React Not Loading Data
- Ensure FastAPI server is running on port 8000
- Check browser console for CORS errors
- Verify API proxy configuration in `vite.config.js`

### Java Not Writing Logs
- Check file permissions in project directory
- Verify Java compilation: `javac LogGenerator.java`
- Ensure `app.log` is not locked by another process

### Email Alerts Not Working
- Verify SMTP credentials
- For Gmail, use App Password (not regular password)
- Check firewall/antivirus blocking SMTP

## 📝 Job Requirements Alignment

This project demonstrates the following skills for Bandhan Life:

✅ **React & JavaScript** - Modern dashboard with real-time updates  
✅ **Python** - Log monitoring, parsing, and automation  
✅ **SQL & MySQL** - Database design and data persistence  
✅ **Java** - Log generation and file I/O operations  
✅ **API Development** - FastAPI REST endpoints  
✅ **Ticketing Systems** - Incident resolution workflow  
✅ **Cloud Awareness** - AWS-ready architecture notes  

## 📄 License

This project is created for demonstration purposes.

## 👤 Author

Built as a portfolio project to demonstrate full-stack development skills with multiple programming languages.
