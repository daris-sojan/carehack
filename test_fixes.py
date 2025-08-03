#!/usr/bin/env python3
"""
Test script to verify that the fixes work correctly
"""

from app import app, db, Parent, Student, Vaccination, NotificationService
from datetime import date, datetime

def test_imports():
    """Test that all imports work correctly"""
    try:
        from twilio.rest import Client
        print("✓ Twilio Client import successful")
        return True
    except ImportError as e:
        print(f"✗ Twilio Client import failed: {e}")
        return False

def test_notification_service():
    """Test the notification service"""
    with app.app_context():
        try:
            # Test in-app notification (should work even without Twilio)
            result = NotificationService.send_in_app_notification(
                user_type='parent',
                user_id=1,
                title='Test Notification',
                message='This is a test notification',
                notification_type='info'
            )
            print(f"✓ In-app notification test: {'Success' if result else 'Failed'}")
            return result
        except Exception as e:
            print(f"✗ Notification service test failed: {e}")
            return False

def test_vaccination_reminder():
    """Test vaccination reminder functionality"""
    with app.app_context():
        try:
            # Get a student and test vaccination reminder
            student = Student.query.first()
            if student:
                result = NotificationService.send_vaccination_reminder(student)
                print(f"✓ Vaccination reminder test: {'Success' if result else 'Failed'}")
                return result
            else:
                print("✗ No students found for testing")
                return False
        except Exception as e:
            print(f"✗ Vaccination reminder test failed: {e}")
            return False

def test_parent_phone():
    """Test that parents have phone numbers"""
    with app.app_context():
        try:
            parent = Parent.query.first()
            if parent and hasattr(parent, 'phone'):
                print(f"✓ Parent phone field exists: {parent.phone}")
                return True
            else:
                print("✗ Parent phone field missing")
                return False
        except Exception as e:
            print(f"✗ Parent phone test failed: {e}")
            return False

def run_all_tests():
    """Run all tests"""
    print("Running CareHack fix verification tests...\n")
    
    tests = [
        ("Import Tests", test_imports),
        ("Parent Phone Field", test_parent_phone),
        ("Notification Service", test_notification_service),
        ("Vaccination Reminder", test_vaccination_reminder),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "="*50)
    print("TEST SUMMARY:")
    print("="*50)
    
    passed = 0
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nPassed: {passed}/{len(tests)} tests")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The vaccination feature should work now.")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed. Please check the issues above.")

if __name__ == '__main__':
    run_all_tests()
