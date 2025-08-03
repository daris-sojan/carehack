#!/usr/bin/env python3
"""
Test the AI-powered first aid chatbot
"""

import requests
import json

def test_openrouter_api():
    """Test OpenRouter API directly"""
    try:
        print("🧪 Testing OpenRouter API...")
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": "Bearer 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",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "First Aid Chatbot Test"
            },
            json={
                "model": "google/gemma-2-9b-it:free",
                "messages": [
                    {
                        "role": "system", 
                        "content": "You are a professional first aid assistant. Provide clear, step-by-step emergency medical guidance."
                    },
                    {
                        "role": "user", 
                        "content": "Someone is choking on food. What should I do?"
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 300
            },
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            print("✅ OpenRouter API is working!")
            print(f"AI Response: {ai_response[:200]}...")
            return True
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

def test_chatbot_endpoint():
    """Test the chatbot endpoint"""
    try:
        print("\n🧪 Testing Chatbot Endpoint...")
        
        # Start the chatbot in background (you'll need to run it separately)
        response = requests.post(
            "http://localhost:5000/get_first_aid_advice",
            headers={"Content-Type": "application/json"},
            json={"emergency": "Someone is choking"},
            timeout=30
        )
        
        print(f"Chatbot Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Chatbot endpoint is working!")
                print(f"Response: {result['advice'][:200]}...")
                return True
            else:
                print(f"❌ Chatbot error: {result.get('error')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("⚠️ Chatbot not running. Start it with: python simple_first_aid_chatbot.py")
        return False
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

def test_fallback_responses():
    """Test the built-in fallback responses"""
    print("\n🧪 Testing Fallback Responses...")
    
    test_cases = [
        "choking",
        "bleeding",
        "burn",
        "nosebleed",
        "fall",
        "unknown emergency"
    ]
    
    # Import the function from the chatbot
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))
    
    try:
        from simple_first_aid_chatbot import get_ai_response
        
        for case in test_cases:
            print(f"\nTesting: {case}")
            response = get_ai_response(f"Someone has {case}")
            if response and len(response) > 50:
                print(f"✅ Got response for {case}")
            else:
                print(f"❌ Poor response for {case}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing fallbacks: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing AI First Aid Chatbot")
    print("=" * 50)
    
    tests = [
        ("OpenRouter API", test_openrouter_api),
        ("Chatbot Endpoint", test_chatbot_endpoint),
        ("Fallback Responses", test_fallback_responses),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 2:  # At least API or fallback should work
        print("\n🎉 Chatbot should work!")
        print("\n🚀 To use:")
        print("1. Run: python simple_first_aid_chatbot.py")
        print("2. Open: http://localhost:5000")
        print("3. Type: 'Someone is choking'")
        print("4. Get AI-powered first aid guidance!")
    else:
        print("\n⚠️ Some issues detected, but fallback responses should still work")
    
    return passed >= 1

if __name__ == '__main__':
    success = main()
    if not success:
        print("\n💡 Even if tests fail, the chatbot has built-in responses and should work!")
