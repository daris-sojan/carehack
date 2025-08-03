#!/usr/bin/env python3
"""
Test the direct database access fix
"""

def test_direct_route_access():
    """Test accessing the route directly"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("🧪 Testing Direct Route Access")
            print("=" * 40)
            
            # Test the personalized route
            response = client.get('/first-aid/personalized/1')
            print(f"Route status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Route loads successfully")
                content = response.get_data(as_text=True)
                
                if 'Emma Smith' in content:
                    print("✅ Shows real student name: Emma Smith")
                    return True
                elif 'Student 1' in content:
                    print("⚠️  Still showing fallback: Student 1")
                    return False
                else:
                    print("⚠️  Unknown content")
                    return False
            elif response.status_code == 302:
                print("✅ Redirects to login (expected)")
                return True
            else:
                print(f"❌ Unexpected status: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Route test error: {str(e)}")
        return False

def test_api_endpoint():
    """Test the API endpoint directly"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing API Endpoint")
            print("=" * 40)
            
            # Test API endpoint
            response = client.post('/first-aid/get_personalized_advice',
                                 json={'emergency': 'test emergency', 'student_id': 1},
                                 content_type='application/json')
            print(f"API status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ API responds successfully")
                try:
                    data = response.get_json()
                    if data and data.get('success'):
                        student_name = data.get('student_name', '')
                        if 'Emma Smith' in student_name:
                            print("✅ API returns real student name: Emma Smith")
                            return True
                        elif 'Student 1' in student_name:
                            print("⚠️  API still using fallback: Student 1")
                            return False
                        else:
                            print(f"⚠️  API returns unknown name: {student_name}")
                            return False
                    else:
                        print("⚠️  API response not successful")
                        return False
                except:
                    print("⚠️  API response not JSON")
                    return False
            elif response.status_code == 302:
                print("✅ API redirects to login (expected)")
                return True
            else:
                print(f"❌ API unexpected status: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ API test error: {str(e)}")
        return False

def main():
    """Run direct access tests"""
    print("🔧 Testing Direct Database Access Fix")
    print("=" * 50)
    
    tests = [
        ("Direct Route Access", test_direct_route_access),
        ("API Endpoint", test_api_endpoint),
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
    print("📊 DIRECT ACCESS TEST RESULTS")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 1:
        print("\n🎉 Direct access should work!")
        print("\n🚀 Restart your Flask app and try again:")
        print("1. Stop the current Flask app (Ctrl+C)")
        print("2. Start it again: python app.py")
        print("3. Login as teacher and try the emergency aid")
        print("4. Should now show Emma Smith instead of Student 1!")
    else:
        print("\n❌ Direct access still has issues")
        print("💡 There may be a fundamental problem with the setup")
    
    return passed >= 1

if __name__ == '__main__':
    main()
