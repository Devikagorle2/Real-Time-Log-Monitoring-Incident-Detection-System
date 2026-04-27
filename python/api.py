#!/usr/bin/env python3
"""
FastAPI Bridge for Sentinel Dashboard
Provides REST API endpoints for React frontend
"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from database import (
    get_all_incidents,
    get_incident_by_id,
    update_incident_status,
    get_statistics,
    get_daily_trends,
    get_frequent_errors
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Sentinel API", version="1.0.0")

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3002", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class Incident(BaseModel):
    """Incident model representing a log error record"""
    id: int
    timestamp: datetime
    log_level: str
    message: str
    status: str
    created_at: datetime
    updated_at: datetime

class IncidentUpdate(BaseModel):
    """Model for updating incident status"""
    status: str

@app.get("/", tags=["Root"])
def root():
    """Root endpoint - API health check"""
    return {"message": "Sentinel API is running", "version": "1.0.0"}

@app.get("/incidents", response_model=List[Incident], tags=["Incidents"])
def get_incidents(status: Optional[str] = None, page: int = 1, limit: int = 20):
    """Get all incidents with pagination, optionally filtered by status
    
    Args:
        status: Optional filter for incident status ('Open' or 'Resolved')
        page: Page number (default: 1)
        limit: Number of incidents per page (default: 20)
    
    Returns:
        List of incidents ordered by timestamp (newest first)
    """
    incidents = get_all_incidents(status=status, page=page, limit=limit)
    if incidents is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    return incidents

@app.get("/incidents/{incident_id}", response_model=Incident, tags=["Incidents"])
def get_incident(incident_id: int):
    """Get a specific incident by ID
    
    Args:
        incident_id: The unique identifier of the incident
    
    Returns:
        Incident details
    """
    incident = get_incident_by_id(incident_id)
    if incident is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@app.put("/incidents/{incident_id}", tags=["Incidents"])
def update_incident(incident_id: int, update: IncidentUpdate):
    """Update incident status (e.g., mark as resolved)
    
    Args:
        incident_id: The unique identifier of the incident
        update: IncidentUpdate object containing the new status
    
    Returns:
        Success message with updated incident ID and status
    """
    success = update_incident_status(incident_id, update.status)
    if not success:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"message": "Incident updated successfully", "id": incident_id, "status": update.status}

@app.get("/stats", tags=["Analytics"])
def get_stats():
    """Get summary statistics for dashboard
    
    Returns:
        Dictionary containing total errors, open incidents, resolved incidents, and recent errors (last 10 minutes)
    """
    stats = get_statistics()
    if stats is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    return stats

@app.get("/analytics/daily-trends", tags=["Analytics"])
def get_daily_trends_endpoint():
    """Get daily error trends for trend analysis
    
    Returns:
        List of daily error counts grouped by date and log level (last 30 days)
    """
    trends = get_daily_trends()
    if trends is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    return trends

@app.get("/analytics/frequent-errors", tags=["Analytics"])
def get_frequent_errors_endpoint():
    """Get most frequent errors for prioritization
    
    Returns:
        List of top 10 most frequent errors with occurrence counts and last seen timestamp
    """
    errors = get_frequent_errors()
    if errors is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    return errors

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
