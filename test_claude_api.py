#!/usr/bin/env python3
"""
Simple Claude API Test Script
This script tests the Claude API directly to see if it's working properly.
"""

import os
from dotenv import load_dotenv
import anthropic

def test_claude_api():
    """Test the Claude API with a simple request"""
    
    # Load environment variables
    load_dotenv()
    
    # Get API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    print("🔍 Testing Claude API...")
    print(f"API Key present: {'Yes' if api_key else 'No'}")
    
    if not api_key:
        print("❌ No API key found in .env file")
        return False
    
    try:
        # Initialize Claude client
        client = anthropic.Anthropic(api_key=api_key)
        print("✅ Claude client initialized")
        
        # Test simple message
        print("📡 Sending test message to Claude...")
        
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=100,
            temperature=0.7,
            messages=[
                {
                    "role": "user", 
                    "content": "Say hello and tell me you're working properly. Keep it short."
                }
            ]
        )
        
        print("✅ API Response received!")
        print(f"📝 Claude says: {response.content[0].text}")
        
        return True
        
    except anthropic.APIError as e:
        print(f"❌ API Error: {e}")
        return False
    except anthropic.RateLimitError as e:
        print(f"❌ Rate Limit Error: {e}")
        return False
    except anthropic.APIConnectionError as e:
        print(f"❌ Connection Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

def test_env_file():
    """Test if .env file exists and has the key"""
    
    print("\n🔍 Checking .env file...")
    
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        return False
    
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        print("❌ ANTHROPIC_API_KEY not found in .env")
        return False
    
    print("✅ .env file found")
    print(f"✅ API key present (starts with: {api_key[:10]}...)")
    return True

if __name__ == "__main__":
    print("🧪 Claude API Test Suite")
    print("=" * 50)
    
    # Test 1: Environment setup
    env_ok = test_env_file()
    
    if not env_ok:
        print("\n❌ Environment setup failed. Check your .env file.")
        exit(1)
    
    # Test 2: API connection
    print("\n" + "=" * 50)
    api_ok = test_claude_api()
    
    print("\n" + "=" * 50)
    if api_ok:
        print("🎉 All tests passed! Claude API is working properly.")
    else:
        print("💥 API test failed. There might be an issue with the Claude API.")
    
    print("=" * 50)
