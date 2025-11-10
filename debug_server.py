#!/usr/bin/env python3
"""
Debug server to isolate the chat endpoint issue
"""

import os
import sys
import traceback
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(current_dir))

print(f"🔍 Debug server starting from: {current_dir}")
print(f"🔍 Python path: {sys.path[:3]}")

try:
    print("🔍 Testing imports...")
    
    # Test basic imports
    from fastapi import FastAPI
    print("✅ FastAPI imported")
    
    from database import db
    print("✅ Database imported")
    
    # Test database connection
    db.connect()
    print("✅ Database connected")
    
    # Test Claude agent import
    from claude_agent import chat_with_claude_agent
    print("✅ Claude agent imported")
    
    # Test Claude agent function
    result = chat_with_claude_agent("test", None)
    print(f"✅ Claude agent test: {result[:50]}...")
    
    # Test main app import
    from main import app
    print("✅ Main app imported")
    
    print("\n🎉 All imports successful! Starting server...")
    
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disable reload for debugging
        log_level="debug"
    )
    
except Exception as e:
    print(f"❌ Error during startup: {e}")
    print(f"❌ Full traceback:")
    traceback.print_exc()
    sys.exit(1)