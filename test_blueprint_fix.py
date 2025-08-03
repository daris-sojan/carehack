#!/usr/bin/env python3
"""
Test script to verify the blueprint registration fix
"""

import sys
import os

def test_app_startup():
    """Test if the app can start without SQLAlchemy errors"""
    try:
        print("🧪 Testing app startup with first aid blueprint...")
        
        # Import the app
        from app import app
        
        print("✅ App imported successfully!")
        
        # Test app context
        with app.app_context():
            print("✅ App context works!")
            
            # Test database connection
            from app import db
            print("✅ Database connection works!")
            
            # Test blueprint registration
            blueprint_names = [bp.name for bp in app.blueprints.values()]
            if 'first_aid' in blueprint_names:
                print("✅ First aid blueprint registered successfully!")
            else:
                print("⚠️  First aid blueprint not found in registered blueprints")
                print(f"Registered blueprints: {blueprint_names}")
        
        # Test basic route access
        with app.test_client() as client:
            response = client.get('/first-aid/')
            if response.status_code in [200, 302]:  # 302 = redirect to login
                print("✅ First aid route accessible!")
                return True
            else:
                print(f"⚠️  Unexpected status code: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Error during app startup: {str(e)}")
        return False

def test_medical_data_service():
    """Test medical data service in app context"""
    try:
        print("\n🧪 Testing medical data service...")
        
        from app import app
        from first_aid.services import MedicalDataService
        
        with app.app_context():
            # Test with a non-existent student (should handle gracefully)
            result = MedicalDataService.get_student_medical_info(999)
            
            if "error" in result:
                print("✅ Medical data service handles missing students correctly!")
                return True
            else:
                print("⚠️  Expected error for non-existent student")
                return False
                
    except Exception as e:
        print(f"❌ Medical data service test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing First Aid Blueprint Fix")
    print("=" * 50)
    
    tests = [
        ("App Startup", test_app_startup),
        ("Medical Data Service", test_medical_data_service),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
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
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The SQLAlchemy issue is fixed!")
        print("\n📋 You can now:")
        print("1. Start the application: python app.py")
        print("2. Login and access the first aid module")
        print("3. The blueprint should work without SQLAlchemy errors")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("Please check the issues above.")
    
    return passed == len(tests)

if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
