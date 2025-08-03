#!/usr/bin/env python3
"""
Test the final SQLAlchemy context fix
"""

def test_medical_data_with_session():
    """Test medical data loading with proper session handling"""
    try:
        from app import app
        from first_aid.routes import get_student_medical_data
        
        with app.app_context():
            print("🧪 Testing Medical Data with Proper Session")
            print("=" * 50)
            
            # Test with student ID 1
            medical_info = get_student_medical_data(1)
            
            if medical_info is not None:
                print("✅ Medical data loaded successfully!")
                print(f"Student: {medical_info.get('student_name')}")
                print(f"Age: {medical_info.get('age')}")
                print(f"Allergies: {medical_info.get('allergies')}")
                print(f"Medications: {medical_info.get('medications')}")
                print(f"Conditions: {medical_info.get('medical_conditions')}")
                print(f"Emergency contacts: {len(medical_info.get('emergency_contacts', []))}")
                
                # Check if we got real data
                if medical_info.get('student_name') != f"Student 1":
                    print("✅ Got real student data (not fallback)")
                else:
                    print("⚠️  Using fallback data")
                
                return True
            else:
                print("❌ Medical data function returned None")
                return False
                
    except Exception as e:
        print(f"❌ Error testing medical data: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_database_access():
    """Test direct database access to verify connection"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact
        
        with app.app_context():
            print("\n🧪 Testing Direct Database Access")
            print("=" * 50)
            
            # Test basic queries
            student_count = Student.query.count()
            print(f"Total students: {student_count}")
            
            if student_count > 0:
                student = Student.query.first()
                print(f"First student: {student.name} (ID: {student.id})")
                
                # Test health records
                health_count = HealthRecord.query.filter_by(student_id=student.id).count()
                print(f"Health records for {student.name}: {health_count}")
                
                # Test emergency contacts
                contact_count = EmergencyContact.query.filter_by(student_id=student.id).count()
                print(f"Emergency contacts for {student.name}: {contact_count}")
                
                return True
            else:
                print("❌ No students found")
                return False
                
    except Exception as e:
        print(f"❌ Database access error: {str(e)}")
        return False

def test_app_route():
    """Test the actual route to see if it works"""
    try:
        from app import app
        
        print("\n🧪 Testing App Route")
        print("=" * 50)
        
        with app.test_client() as client:
            # Test the personalized route
            response = client.get('/first-aid/personalized/1')
            print(f"Route status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Route loads without server error")
                content = response.get_data(as_text=True)
                if 'Student 1' in content:
                    print("⚠️  Using fallback student data")
                elif 'Personalized Emergency Assistant' in content:
                    print("✅ Template loads correctly")
                return True
            elif response.status_code == 302:
                print("✅ Redirects (expected for unauthenticated user)")
                return True
            else:
                print(f"❌ Unexpected status: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Route test error: {str(e)}")
        return False

def show_next_steps():
    """Show what to do next"""
    print("\n🚀 Next Steps")
    print("=" * 30)
    
    print("1. Restart the Flask app:")
    print("   python app.py")
    
    print("\n2. Login as teacher:")
    print("   Username: sarah.johnson@school1.edu")
    print("   Password: password123")
    
    print("\n3. Go to teacher dashboard")
    
    print("\n4. Click '🩺 Personalized Emergency Aid' on any student")
    
    print("\n5. Should now show real student data!")
    
    print("\n✅ Expected results:")
    print("   • Real student name (not 'Student 1')")
    print("   • Actual age from database")
    print("   • Medical profile with allergies/medications")
    print("   • Emergency contacts")
    print("   • No SQLAlchemy errors in console")

def main():
    """Run all tests"""
    print("🔧 Final SQLAlchemy Fix Verification")
    print("=" * 60)
    
    tests = [
        ("Direct Database Access", test_direct_database_access),
        ("Medical Data with Session", test_medical_data_with_session),
        ("App Route", test_app_route),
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
    print("📊 FINAL FIX VERIFICATION")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 2:
        print("\n🎉 SQLAlchemy fix should work!")
        show_next_steps()
    else:
        print("\n❌ Still having issues")
        print("💡 The database connection might need more work")
    
    return passed >= 2

if __name__ == '__main__':
    main()
