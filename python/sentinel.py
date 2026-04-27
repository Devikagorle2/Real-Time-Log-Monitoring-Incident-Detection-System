#!/usr/bin/env python3
"""
Sentinel: Real-Time Log Analysis & Incident Monitoring System
Monitors app.log file for errors using watchdog and stores them in MySQL database
This uses professional file system monitoring similar to Splunk and AWS CloudWatch
"""

import time
import re
import os
import logging
from dotenv import load_dotenv
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import mysql.connector
from mysql.connector import Error
from datetime import datetime
from alerting import is_critical_error, send_critical_alert

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sentinel.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
LOG_FILE = "../app.log"
WATCH_PATH = ".."  # Watch the parent directory where app.log is created
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'your_password'),
    'database': os.getenv('DB_NAME', 'sentinel_db')
}

# Regex pattern to parse log lines
LOG_PATTERN = r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] (\w+): (.+)'

# Pattern to detect ERROR lines
ERROR_PATTERN = re.compile(r"ERROR")

def save_to_database(log_line):
    try:
        # Establish connection
        db = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'your_username'),
            password=os.getenv('DB_PASSWORD', 'your_password'),
            database=os.getenv('DB_NAME', 'sentinel_db')
        )
        cursor = db.cursor()

        # SQL Query to insert the incident
        # We assume the log format is: [Timestamp] LEVEL: Message
        # Simple split for demonstration:
        parts = log_line.split(":", 1)
        log_level = "ERROR" # You can parse this dynamically
        message = parts[1].strip() if len(parts) > 1 else log_line

        sql = "INSERT INTO incidents (log_level, message) VALUES (%s, %s)"
        values = (log_level, message)

        cursor.execute(sql, values)
        db.commit()
        
        logger.info(f"Incident saved to Database. ID: {cursor.lastrowid}")

    except mysql.connector.Error as err:
        logger.error(f"Database Error: {err}")
    finally:
        if db.is_connected():
            cursor.close()
            db.close()

def create_database_connection():
    """Create and return MySQL database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            logger.info("Successfully connected to MySQL database")
            return connection
    except Error as e:
        logger.error(f"Error connecting to MySQL: {e}")
        return None

def insert_incident(connection, timestamp, log_level, message):
    """Insert a new incident into the database"""
    try:
        cursor = connection.cursor()
        query = """
            INSERT INTO incidents (timestamp, log_level, message, status)
            VALUES (%s, %s, %s, 'Open')
        """
        cursor.execute(query, (timestamp, log_level, message))
        connection.commit()
        logger.info(f"Incident recorded: [{log_level}] {message}")
        
        # Check if this is a critical error and send alert
        if is_critical_error(log_level, message):
            send_critical_alert(timestamp, log_level, message)
        
        cursor.close()
    except Error as e:
        logger.error(f"Error inserting incident: {e}")

def parse_log_line(line):
    """Parse a log line and extract components"""
    match = re.match(LOG_PATTERN, line.strip())
    if match:
        timestamp_str, log_level, message = match.groups()
        return timestamp_str, log_level, message
    return None, None, None

class LogHandler(FileSystemEventHandler):
    """
    Handles file system events for the log file
    This is the "brain" of the Sentinel system
    """
    def __init__(self, file_path, connection):
        self.file_path = file_path
        self.connection = connection
        self.file = None
        self._init_file()

    def _init_file(self):
        """Initialize file handle and seek to end for new logs only"""
        if os.path.exists(self.file_path):
            self.file = open(self.file_path, "r")
            # Move to the end of the file so we only see NEW logs
            self.file.seek(0, 2)
            logger.info(f"Watching for new logs in: {self.file_path}")
        else:
            logger.info(f"Waiting for log file to be created: {self.file_path}")
            self.file = None

    def on_modified(self, event):
        """Called when file is modified (new log lines added)"""
        if event.src_path.endswith("app.log"):
            # Reinitialize file if it wasn't open
            if self.file is None:
                self._init_file()
                return
            
            # Read new lines
            line = self.file.readline()
            while line:
                self.process_log(line.strip())
                line = self.file.readline()

    def process_log(self, log_line):
        """Process a single log line"""
        if not log_line:
            return
        
        # Check if the line contains "ERROR" or "WARN"
        if ERROR_PATTERN.search(log_line) or "WARN" in log_line:
            timestamp, log_level, message = parse_log_line(log_line)
            
            if timestamp and log_level and message:
                logger.warning(f"{log_level} DETECTED: {message}")
                # Save to database
                insert_incident(self.connection, timestamp, log_level, message)
            else:
                logger.warning(f"Could not parse log line: {log_line}")
        else:
            # Optional: Print INFO logs for debugging
            # print(f"✅ Normal Log: {log_line}")
            pass

if __name__ == "__main__":
    logger.info("Sentinel: Real-Time Log Analysis System")
    logger.info("=" * 50)
    
    # Create database connection
    connection = create_database_connection()
    if not connection:
        logger.error("Failed to connect to database. Exiting.")
        exit(1)
    
    # Set up file system observer
    event_handler = LogHandler(LOG_FILE, connection)
    observer = Observer()
    observer.schedule(event_handler, WATCH_PATH, recursive=False)
    
    logger.info("Starting file system observer...")
    observer.start()
    
    try:
        logger.info("Sentinel is watching app.log for errors...")
        logger.info("Press Ctrl+C to stop")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Sentinel monitor stopped by user")
        observer.stop()
    finally:
        observer.join()
        if connection and connection.is_connected():
            connection.close()
            logger.info("Database connection closed")
        logger.info("Sentinel shutdown complete")
