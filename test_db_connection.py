#!/usr/bin/env python3
"""
Test database connection and first aid module integration
"""

def test_database_connection():
    """Test basic database connectivity"""
    try:
        print("🧪 Testing database connection...")
        
        # Import the app and establish context
        from app import app, db, Student, Parent
        
        with app.app_context():
            print("✅ App context established!")
            
            # Test basic query
            student_count = Student.query.count()
            parent_count = Parent.query.count()
            
            print(f"✅ Database query successful!")
            print(f"   - Students: {student_count}")
            print(f"   - Parents: {parent_count}")
            
            # Test getting a specific student
            if student_count > 0:
                first_student = Student.query.first()
                print(f"✅ Sample student: {first_student.name} (Age: {first_student.age})")
                
                # Test parent relationship
                if first_student.parent:
                    print(f"✅ Parent relationship: {first_student.parent.username}")
                
                return True
            else:
                print("⚠️  No students found in database")
                return False
                
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False

def test_first_aid_service():
    """Test first aid medical data service"""
    try:
        print("\n🧪 Testing First Aid Medical Data Service...")
        
        from app import app
        from first_aid.services import MedicalDataService
        
        with app.app_context():
            # Test with first student
            result = MedicalDataService.get_student_medical_info(1)
            
            if "error" not in result:
                print("✅ Medical data service working!")
                print(f"   - Student: {result.get('student_name', 'Unknown')}")
                print(f"   - Age: {result.get('age', 'Unknown')}")
                print(f"   - Allergies: {result.get('allergies', [])}")
                return True
            else:
                print(f"⚠️  Medical data service returned error: {result['error']}")
                return False
                
    except Exception as e:
        print(f"❌ First aid service test failed: {str(e)}")
        return False

def test_blueprint_routes():
    """Test first aid blueprint routes"""
    try:
        print("\n🧪 Testing First Aid Blueprint Routes...")
        
        from app import app
        
        with app.test_client() as client:
            # Test main first aid route
            response = client.get('/first-aid/')
            
            if response.status_code == 302:  # Redirect to login
                print("✅ First aid route accessible (redirected to login)")
                return True
            elif response.status_code == 200:
                print("✅ First aid route accessible!")
                return True
            else:
                print(f"⚠️  Unexpected status code: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Blueprint route test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing CareHack Database and First Aid Integration")
    print("=" * 60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("First Aid Service", test_first_aid_service),
        ("Blueprint Routes", test_blueprint_routes),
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
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The application should work correctly!")
        print("\n📋 Next steps:")
        print("1. Start the application: python app.py")
        print("2. Login as a parent or teacher")
        print("3. Click 'Emergency First Aid' button")
        print("4. Test the emergency assessment")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        if passed == 0:
            print("💡 Try running: python fix_database.py")
        else:
            print("💡 Check the specific errors above")
    
    return passed == len(tests)

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        sys.exit(1)
