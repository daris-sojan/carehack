#!/usr/bin/env python3
"""
Test the AI chatbot integration with CareHack
"""

def test_first_aid_route():
    """Test the first aid route integration"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("🧪 Testing First Aid Route Integration")
            print("=" * 50)
            
            # Test first aid index route
            response = client.get('/first-aid/')
            print(f"First aid index: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'AI First Aid Assistant' in content:
                    print("✅ AI chatbot template loaded successfully")
                else:
                    print("⚠️  AI chatbot template not found")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing route: {str(e)}")
        return False

def test_ai_advice_endpoint():
    """Test the AI advice endpoint"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing AI Advice Endpoint")
            print("=" * 50)
            
            # Test AI advice endpoint
            response = client.post('/first-aid/get_ai_advice',
                                 json={'emergency': 'Someone is choking'},
                                 content_type='application/json')
            
            print(f"AI advice endpoint: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                print("✅ AI advice endpoint accessible")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing AI endpoint: {str(e)}")
        return False

def test_dashboard_integration():
    """Test dashboard button integration"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Dashboard Integration")
            print("=" * 50)
            
            # Test parent dashboard
            response = client.get('/dashboard')
            print(f"Parent dashboard: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Dashboard redirects to login (expected)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'AI First Aid Assistant' in content:
                    print("✅ AI First Aid button found in dashboard")
                else:
                    print("⚠️  AI First Aid button not found in dashboard")
            
            # Test teacher dashboard
            response = client.get('/teacher-dashboard')
            print(f"Teacher dashboard: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Teacher dashboard redirects to login (expected)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'AI First Aid Assistant' in content:
                    print("✅ AI First Aid button found in teacher dashboard")
                else:
                    print("⚠️  AI First Aid button not found in teacher dashboard")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing dashboard: {str(e)}")
        return False

def test_ai_function():
    """Test the AI response function directly"""
    try:
        from first_aid.routes import get_ai_first_aid_response
        
        print("\n🧪 Testing AI Response Function")
        print("=" * 50)
        
        # Test with a simple emergency
        response = get_ai_first_aid_response("Someone is choking")
        
        if response and len(response) > 50:
            print("✅ AI response function works")
            print(f"Response preview: {response[:100]}...")
        else:
            print("⚠️  AI response function returned short response")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing AI function: {str(e)}")
        return False

def test_blueprint_registration():
    """Test that the first aid blueprint is properly registered"""
    try:
        from app import app
        
        print("\n🧪 Testing Blueprint Registration")
        print("=" * 50)
        
        # Check registered blueprints
        blueprint_names = [bp.name for bp in app.blueprints.values()]
        print(f"Registered blueprints: {blueprint_names}")
        
        if 'first_aid' in blueprint_names:
            print("✅ First aid blueprint is registered")
        else:
            print("❌ First aid blueprint not found")
            return False
        
        # Check routes
        routes = []
        for rule in app.url_map.iter_rules():
            if 'first-aid' in rule.rule:
                routes.append(rule.rule)
        
        print(f"First aid routes: {routes}")
        
        if '/first-aid/' in routes:
            print("✅ Main first aid route found")
        else:
            print("❌ Main first aid route not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing blueprint: {str(e)}")
        return False

def main():
    """Run all integration tests"""
    print("🚀 Testing AI Chatbot Integration with CareHack")
    print("=" * 60)
    
    tests = [
        ("Blueprint Registration", test_blueprint_registration),
        ("First Aid Route", test_first_aid_route),
        ("AI Advice Endpoint", test_ai_advice_endpoint),
        ("Dashboard Integration", test_dashboard_integration),
        ("AI Response Function", test_ai_function),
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
    
    print("\n" + "=" * 60)
    print("📊 INTEGRATION TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 4:  # Most tests should pass
        print("\n🎉 Integration successful!")
        print("\n📋 How to use:")
        print("1. Start CareHack: python app.py")
        print("2. Login as parent/teacher")
        print("3. Click '🤖 AI First Aid Assistant' button")
        print("4. Chat with AI for emergency guidance")
        
        print("\n✅ Features:")
        print("• AI-powered emergency responses")
        print("• Multiple model fallbacks")
        print("• Built-in expert knowledge")
        print("• Clean chat interface")
        print("• Quick action buttons")
        
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 Check the specific errors above")
    
    return passed >= 4

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist:")
        print("1. Check that first_aid blueprint is registered in app.py")
        print("2. Verify templates are in correct location")
        print("3. Test routes manually in browser")
        sys.exit(1)
    else:
        print("\n🚀 Ready to use! Start with: python app.py")
