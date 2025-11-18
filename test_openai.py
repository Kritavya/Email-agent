#!/usr/bin/env python3
"""Test OpenAI API key validity."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from dotenv import load_dotenv
load_dotenv(override=True)

print("=" * 60)
print("OpenAI API Key Test")
print("=" * 60)

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("\n✗ OPENAI_API_KEY not found in environment!")
    sys.exit(1)

print(f"\n1. API Key found: {api_key[:20]}...")
print(f"   Length: {len(api_key)} characters")

# Test if key format is valid
if api_key.startswith("sk-proj-"):
    print("   ✓ Key format looks valid (project key)")
elif api_key.startswith("sk-"):
    print("   ✓ Key format looks valid (user key)")
else:
    print("   ⚠ Warning: Key doesn't start with 'sk-' - may be invalid")

# Try to use the key
print("\n2. Testing API connection...")
try:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    # Try a simple completion
    print("   Sending test request to OpenAI...")
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Use cheaper model for testing
        messages=[
            {"role": "user", "content": "Say 'test successful'"}
        ],
        max_tokens=10
    )
    
    result = response.choices[0].message.content
    print(f"   ✓ API Response: {result}")
    print("   ✓ OpenAI API key is VALID and working!")
    
except Exception as e:
    print(f"   ✗ API test failed: {e}")
    print("\n   Possible issues:")
    print("   - API key is invalid or expired")
    print("   - No credits/quota remaining")
    print("   - Network connection issue")
    print("   - Rate limit exceeded")
    
    if "quota" in str(e).lower() or "billing" in str(e).lower():
        print("\n   💡 TIP: Free tier keys need billing setup at https://platform.openai.com/settings/organization/billing")

print("\n" + "=" * 60)
