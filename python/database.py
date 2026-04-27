#!/usr/bin/env python3
"""
Database module for Sentinel
Contains all SQL queries and database operations
Separates database logic from API endpoints for cleaner code
"""

import logging
import os
from dotenv import load_dotenv
from mysql.connector import Error
import mysql.connector

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'your_password'),
    'database': os.getenv('DB_NAME', 'sentinel_db')
}


def get_db_connection():
    """Create and return MySQL database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        logger.error(f"Database connection error: {e}")
        return None


def get_all_incidents(status=None, page=1, limit=20):
    """Get incidents with optional status filter and pagination
    
    Args:
        status: Optional filter for incident status ('Open' or 'Resolved')
        page: Page number (default: 1)
        limit: Number of incidents per page (default: 20)
    
    Returns:
        List of incident dictionaries
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        offset = (page - 1) * limit
        
        if status:
            query = "SELECT * FROM incidents WHERE status = %s ORDER BY timestamp DESC LIMIT %s OFFSET %s"
            cursor.execute(query, (status, limit, offset))
        else:
            query = "SELECT * FROM incidents ORDER BY timestamp DESC LIMIT %s OFFSET %s"
            cursor.execute(query, (limit, offset))
        
        incidents = cursor.fetchall()
        cursor.close()
        connection.close()
        return incidents
    except Error as e:
        logger.error(f"Error fetching incidents: {e}")
        connection.close()
        return None


def get_incident_by_id(incident_id):
    """Get a specific incident by ID
    
    Args:
        incident_id: The unique identifier of the incident
    
    Returns:
        Incident dictionary or None if not found
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM incidents WHERE id = %s"
        cursor.execute(query, (incident_id,))
        incident = cursor.fetchone()
        cursor.close()
        connection.close()
        return incident
    except Error as e:
        logger.error(f"Error fetching incident {incident_id}: {e}")
        connection.close()
        return None


def update_incident_status(incident_id, status):
    """Update incident status
    
    Args:
        incident_id: The unique identifier of the incident
        status: New status ('Open' or 'Resolved')
    
    Returns:
        True if successful, False otherwise
    """
    connection = get_db_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # If marking as Resolved, set resolved_at timestamp
        if status == 'Resolved':
            query = "UPDATE incidents SET status = %s, resolved_at = NOW() WHERE id = %s"
        else:
            query = "UPDATE incidents SET status = %s WHERE id = %s"
        
        cursor.execute(query, (status, incident_id))
        connection.commit()
        
        affected_rows = cursor.rowcount
        cursor.close()
        connection.close()
        
        return affected_rows > 0
    except Error as e:
        logger.error(f"Error updating incident {incident_id}: {e}")
        connection.close()
        return False


def get_statistics():
    """Get summary statistics for dashboard
    
    Returns:
        Dictionary containing total errors, open incidents, resolved incidents, and recent errors
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Total incidents
        cursor.execute("SELECT COUNT(*) as total FROM incidents")
        total = cursor.fetchone()['total']
        
        # Open incidents
        cursor.execute("SELECT COUNT(*) as open FROM incidents WHERE status = 'Open'")
        open_count = cursor.fetchone()['open']
        
        # Resolved incidents
        cursor.execute("SELECT COUNT(*) as resolved FROM incidents WHERE status = 'Resolved'")
        resolved = cursor.fetchone()['resolved']
        
        # Recent errors (last 10 minutes)
        cursor.execute("""
            SELECT COUNT(*) as recent 
            FROM incidents 
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 10 MINUTE)
        """)
        recent = cursor.fetchone()['recent']
        
        cursor.close()
        connection.close()
        
        return {
            "total_errors": total,
            "open_incidents": open_count,
            "resolved_incidents": resolved,
            "recent_errors": recent
        }
    except Error as e:
        logger.error(f"Error fetching statistics: {e}")
        connection.close()
        return None


def get_daily_trends():
    """Get daily error trends for trend analysis
    
    Returns:
        List of daily error counts grouped by date and log level (last 30 days)
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT 
                DATE(timestamp) as date,
                log_level,
                COUNT(*) as error_count
            FROM incidents
            WHERE log_level = 'ERROR'
            GROUP BY DATE(timestamp), log_level
            ORDER BY date DESC
            LIMIT 30
        """
        cursor.execute(query)
        trends = cursor.fetchall()
        cursor.close()
        connection.close()
        return trends
    except Error as e:
        logger.error(f"Error fetching daily trends: {e}")
        connection.close()
        return None


def get_frequent_errors():
    """Get most frequent errors for prioritization
    
    Returns:
        List of top 10 most frequent errors with occurrence counts and last seen timestamp
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT 
                message,
                COUNT(*) as occurrence_count,
                MAX(timestamp) as last_seen,
                status
            FROM incidents
            WHERE log_level = 'ERROR'
            GROUP BY message, status
            ORDER BY occurrence_count DESC
            LIMIT 10
        """
        cursor.execute(query)
        errors = cursor.fetchall()
        cursor.close()
        connection.close()
        return errors
    except Error as e:
        logger.error(f"Error fetching frequent errors: {e}")
        connection.close()
        return None
