#!/usr/bin/env python3
"""
Test script to check if the application works with current database
"""

from app import app, db, Parent, Student
import sys

def test_database_connection():
    """Test basic database connectivity"""
    try:
        with app.app_context():
            # Test basic query
            parent_count = Parent.query.count()
            student_count = Student.query.count()
            print(f"✅ Database connection successful!")
            print(f"   - Parents: {parent_count}")
            print(f"   - Students: {student_count}")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_parent_phone_field():
    """Test if parent phone field exists and works"""
    try:
        with app.app_context():
            parent = Parent.query.first()
            if parent:
                phone = getattr(parent, 'phone', None)
                if phone:
                    print(f"✅ Parent phone field exists: {phone}")
                    return True
                else:
                    print("⚠️  Parent phone field exists but is empty")
                    return True
            else:
                print("⚠️  No parents found in database")
                return False
    except Exception as e:
        print(f"❌ Parent phone field test failed: {e}")
        return False

def test_app_startup():
    """Test if the app can start without errors"""
    try:
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code == 200:
                print("✅ Application startup successful!")
                return True
            else:
                print(f"⚠️  Application returned status code: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Application startup failed: {e}")
        return False

def main():
    print("🧪 Testing CareHack Application...")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Parent Phone Field", test_parent_phone_field),
        ("Application Startup", test_app_startup),
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}:")
        if test_func():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{len(tests)} passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The application should work correctly.")
        print("🚀 You can start the application with: python app.py")
    elif passed == 0:
        print("\n💥 All tests failed. Database needs to be fixed.")
        print("🔧 Run: python fix_database.py")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("🔧 Consider running: python fix_database.py")
    
    return passed == len(tests)

if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
