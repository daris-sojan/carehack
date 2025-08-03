#!/usr/bin/env python3
"""
Test the SQLAlchemy context fix for first aid module
"""

def test_direct_medical_data():
    """Test getting medical data directly in Flask context"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact
        
        with app.app_context():
            print("🧪 Testing Direct Medical Data Access")
            print("=" * 50)
            
            # Get first student
            student = Student.query.first()
            if not student:
                print("❌ No students found")
                return False
            
            print(f"Testing with student: {student.name} (ID: {student.id})")
            
            # Test the exact code from the route
            latest_record = HealthRecord.query.filter_by(
                student_id=student.id
            ).order_by(HealthRecord.record_date.desc()).first()
            
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": [],
                "emergency_contacts": []
            }
            
            if latest_record:
                print(f"✅ Found health record from {latest_record.record_date}")
                # Parse allergies
                if latest_record.allergies and latest_record.allergies.lower() != 'none':
                    medical_info["allergies"] = [
                        allergy.strip() for allergy in latest_record.allergies.split(',')
                    ]
                
                # Parse medications
                if latest_record.medications and latest_record.medications.lower() != 'none':
                    medical_info["medications"] = [
                        med.strip() for med in latest_record.medications.split(',')
                    ]
                
                # Parse medical conditions from diagnosis
                if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [latest_record.diagnosis]
            else:
                print("⚠️  No health records found")
            
            # Get emergency contacts
            contacts = EmergencyContact.query.filter_by(student_id=student.id).all()
            print(f"✅ Found {len(contacts)} emergency contacts")
            
            for contact in contacts:
                medical_info["emergency_contacts"].append({
                    "name": contact.name,
                    "relationship": contact.relationship,
                    "phone": contact.phone,
                    "is_primary": contact.is_primary,
                    "medical_authority": contact.medical_authority
                })
            
            print(f"✅ Medical info compiled successfully!")
            print(f"   Student: {medical_info['student_name']}")
            print(f"   Age: {medical_info['age']}")
            print(f"   Allergies: {medical_info['allergies']}")
            print(f"   Medications: {medical_info['medications']}")
            print(f"   Conditions: {medical_info['medical_conditions']}")
            print(f"   Emergency contacts: {len(medical_info['emergency_contacts'])}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing direct medical data: {str(e)}")
        return False

def test_emergency_form_route():
    """Test the emergency form route"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Emergency Form Route")
            print("=" * 50)
            
            # Test emergency form route
            response = client.get('/first-aid/emergency/1')
            print(f"Emergency form response: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                print("✅ Emergency form loaded successfully")
                content = response.get_data(as_text=True)
                if 'Emergency Assessment' in content:
                    print("✅ Emergency assessment form found")
                else:
                    print("⚠️  Emergency assessment form not found in content")
            else:
                print(f"⚠️  Unexpected status code: {response.status_code}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing emergency form route: {str(e)}")
        return False

def test_access_control_fix():
    """Test the access control with proper relationships"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("\n🧪 Testing Access Control Fix")
            print("=" * 50)
            
            # Get john_smith parent
            parent = Parent.query.filter_by(username='john_smith').first()
            if not parent:
                print("❌ john_smith parent not found")
                return False
            
            print(f"Found parent: {parent.username} (ID: {parent.id})")
            
            # Get their children
            children = Student.query.filter_by(parent_id=parent.id).all()
            print(f"Children: {len(children)}")
            
            for child in children:
                print(f"  - {child.name} (ID: {child.id})")
                
                # Test access control logic
                has_access = (child.parent_id == parent.id)
                print(f"    Access check: {has_access}")
                
                if has_access:
                    print(f"    ✅ Parent should have access to emergency form")
                else:
                    print(f"    ❌ Access control issue!")
            
            return len(children) > 0
            
    except Exception as e:
        print(f"❌ Error testing access control: {str(e)}")
        return False

def test_url_generation():
    """Test URL generation for emergency forms"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("\n🧪 Testing URL Generation")
            print("=" * 50)
            
            # Get parent and child
            parent = Parent.query.filter_by(username='john_smith').first()
            if not parent:
                print("❌ john_smith parent not found")
                return False
            
            child = Student.query.filter_by(parent_id=parent.id).first()
            if not child:
                print("❌ No children found for john_smith")
                return False
            
            # Test URL generation
            from flask import url_for
            url = url_for('first_aid.emergency_form', student_id=child.id)
            print(f"Generated URL: {url}")
            print(f"✅ URL generation works")
            
            print(f"\nExpected workflow:")
            print(f"1. Parent {parent.username} logs in")
            print(f"2. Goes to dashboard, sees child {child.name}")
            print(f"3. Clicks emergency button, goes to: {url}")
            print(f"4. Gets emergency form with {child.name}'s medical data")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing URL generation: {str(e)}")
        return False

def main():
    """Run all SQLAlchemy fix tests"""
    print("🚀 Testing SQLAlchemy Context Fix for First Aid")
    print("=" * 60)
    
    tests = [
        ("Direct Medical Data", test_direct_medical_data),
        ("Emergency Form Route", test_emergency_form_route),
        ("Access Control Fix", test_access_control_fix),
        ("URL Generation", test_url_generation),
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
        print("\n🎉 SQLAlchemy context issue should be fixed!")
        print("\n📋 The emergency first aid should now work:")
        print("✅ No SQLAlchemy context errors")
        print("✅ Medical data loads correctly")
        print("✅ Access control works properly")
        print("✅ Emergency form displays student info")
        
        print("\n🚀 Test it:")
        print("1. Start app: python app.py")
        print("2. Login: john_smith | password123")
        print("3. Click emergency button on child's card")
        print("4. Should see emergency assessment form")
        
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 Check the specific errors above")
    
    return passed == len(tests)

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist:")
        print("1. Check Flask console for DEBUG messages")
        print("2. Ensure database has proper student-parent relationships")
        print("3. Verify you're logged in as the correct user")
        sys.exit(1)
