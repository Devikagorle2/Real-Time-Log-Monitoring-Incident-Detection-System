#!/usr/bin/env python3
"""
Email Alerting Module for Sentinel
Simulates AWS SNS (Simple Notification Service) for critical error alerts
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# Email Configuration (Update with your credentials)
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',
    'sender_password': 'your_app_password',  # Use App Password for Gmail
    'recipient_email': 'alert_recipient@gmail.com'
}

def send_critical_alert(timestamp, log_level, message):
    """
    Send email alert for critical errors
    This simulates AWS SNS notification service
    """
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['recipient_email']
        msg['Subject'] = f'🚨 CRITICAL ALERT: {log_level} detected in Sentinel'
        
        body = f"""
        <html>
        <body>
            <h2 style="color: #dc2626;">Critical Error Detected</h2>
            <p><strong>Timestamp:</strong> {timestamp}</p>
            <p><strong>Log Level:</strong> {log_level}</p>
            <p><strong>Message:</strong> {message}</p>
            <hr>
            <p style="color: #6b7280; font-size: 12px;">
                This is an automated alert from the Sentinel Log Analysis System.
                In production, this would be sent via AWS SNS.
            </p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.send_message(msg)
        server.quit()
        
        print(f"✓ Email alert sent for critical error: {message[:50]}...")
        return True
        
    except Exception as e:
        print(f"✗ Failed to send email alert: {e}")
        return False

def is_critical_error(log_level, message):
    """
    Determine if an error is critical and requires immediate alerting
    """
    critical_keywords = [
        'timeout', 'critical', 'crash', 'fatal', 'emergency',
        'connection failed', 'database', 'authentication', 'security'
    ]
    
    if log_level == 'ERROR':
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in critical_keywords)
    
    return False

# Example usage (can be integrated into sentinel.py)
if __name__ == "__main__":
    # Test the alerting system
    test_timestamp = "2026-04-27 10:00:00"
    test_level = "ERROR"
    test_message = "Critical: Database Connection Timeout"
    
    if is_critical_error(test_level, test_message):
        send_critical_alert(test_timestamp, test_level, test_message)
