#!/usr/bin/env python3
"""
Start server script to properly run the FastAPI application
"""

import uvicorn
import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

if __name__ == "__main__":
    print(f"Starting server from directory: {current_dir}")
    print(f"Python path: {sys.path[:3]}")
    
    # Import the app
    from main import app
    
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[current_dir]
    )