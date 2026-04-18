#!/usr/bin/env python
"""
Simple script to start the FastAPI backend server
"""
import uvicorn
import os
import sys

# Change to the backenddemo directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("Starting AI Interview Analyser Backend...")
    print("Server will be available at http://localhost:8000")
    print("Docs available at http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
