#!/usr/bin/env python3
"""Test script to verify environment variable loading."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("=" * 60)
print("Environment Variable Test")
print("=" * 60)

# Test 1: Check if .env file exists
env_file = Path(".env")
print(f"\n1. .env file exists: {env_file.exists()}")
if env_file.exists():
    print(f"   Location: {env_file.absolute()}")
    
# Test 2: Try loading with dotenv directly
print("\n2. Loading .env with python-dotenv...")
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
    print("   ✓ dotenv loaded successfully")
except Exception as e:
    print(f"   ✗ Failed to load dotenv: {e}")

# Test 3: Check environment variables
print("\n3. Environment variables:")
openai_key = os.getenv("OPENAI_API_KEY")
google_id = os.getenv("GOOGLE_CLIENT_ID")
google_secret = os.getenv("GOOGLE_CLIENT_SECRET")

print(f"   OPENAI_API_KEY: {'Set (' + openai_key[:20] + '...)' if openai_key else 'NOT SET'}")
print(f"   GOOGLE_CLIENT_ID: {'Set (' + google_id[:30] + '...)' if google_id else 'NOT SET'}")
print(f"   GOOGLE_CLIENT_SECRET: {'Set' if google_secret else 'NOT SET'}")

# Test 4: Try importing config
print("\n4. Testing email_agent config loading...")
try:
    from email_agent.config import settings
    print(f"   ✓ Config imported successfully")
    print(f"   OpenAI API Key: {'Set (' + settings.openai_api_key[:20] + '...)' if settings.openai_api_key else 'NOT SET'}")
    print(f"   OpenAI Model: {settings.openai_model}")
    print(f"   Google Client ID: {'Set' if settings.google_client_id else 'NOT SET'}")
    print(f"   Database URL: {settings.database_url}")
except Exception as e:
    print(f"   ✗ Failed to load config: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
