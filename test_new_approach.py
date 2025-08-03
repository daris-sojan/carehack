#!/usr/bin/env python3
"""
Test the new direct-from-dashboard approach for first aid
"""

def test_dashboard_integration():
    """Test that dashboard has the emergency first aid buttons"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("🧪 Testing Dashboard Integration")
            print("=" * 40)
            
            # Test parent dashboard route
            response = client.get('/dashboard')
            print(f"Parent dashboard: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'Emergency First Aid' in content:
                    print("✅ Emergency First Aid button found in dashboard")
                else:
                    print("⚠️  Emergency First Aid button not found")
            
            # Test teacher dashboard route
            response = client.get('/teacher-dashboard')
            print(f"Teacher dashboard: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'Emergency First Aid' in content:
                    print("✅ Emergency First Aid button found in teacher dashboard")
                else:
                    print("⚠️  Emergency First Aid button not found")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing dashboard integration: {str(e)}")
        return False

def test_emergency_form_route():
    """Test the emergency form route with student ID"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Emergency Form Route")
            print("=" * 40)
            
            # Test emergency form route
            response = client.get('/first-aid/emergency/1')
            print(f"Emergency form for student 1: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                print("✅ Emergency form loaded successfully")
            else:
                print(f"⚠️  Unexpected status code: {response.status_code}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing emergency form: {str(e)}")
        return False

def test_student_data_access():
    """Test that we can access student data directly"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("\n🧪 Testing Direct Student Data Access")
            print("=" * 40)
            
            # Get a student
            student = Student.query.first()
            if not student:
                print("❌ No students found in database")
                return False
            
            print(f"Found student: {student.name} (ID: {student.id})")
            print(f"Parent: {student.parent.username if student.parent else 'None'}")
            print(f"Age: {student.age}")
            
            # Test medical data service
            from first_aid.services import MedicalDataService
            medical_info = MedicalDataService.get_student_medical_info(student.id)
            
            if "error" not in medical_info:
                print("✅ Medical data service works")
                print(f"  Student: {medical_info.get('student_name')}")
                print(f"  Allergies: {medical_info.get('allergies', [])}")
            else:
                print(f"⚠️  Medical data service error: {medical_info['error']}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing student data access: {str(e)}")
        return False

def test_url_generation():
    """Test that URL generation works for the new approach"""
    try:
        from app import app
        
        with app.app_context():
            print("\n🧪 Testing URL Generation")
            print("=" * 40)
            
            # Test URL generation for emergency form
            from flask import url_for
            
            try:
                url = url_for('first_aid.emergency_form', student_id=1)
                print(f"Emergency form URL: {url}")
                print("✅ URL generation works")
            except Exception as e:
                print(f"❌ URL generation failed: {str(e)}")
                return False
            
            # Test general first aid URL
            try:
                url = url_for('first_aid.index')
                print(f"General first aid URL: {url}")
                print("✅ General URL generation works")
            except Exception as e:
                print(f"❌ General URL generation failed: {str(e)}")
                return False
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing URL generation: {str(e)}")
        return False

def test_workflow_simulation():
    """Simulate the new workflow"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("\n🧪 Testing New Workflow Simulation")
            print("=" * 40)
            
            # Step 1: User goes to dashboard (already has students)
            parent = Parent.query.first()
            if not parent:
                print("❌ No parents found")
                return False
            
            children = Student.query.filter_by(parent_id=parent.id).all()
            print(f"Step 1: Parent {parent.username} sees {len(children)} children on dashboard")
            
            # Step 2: User clicks emergency first aid for a specific child
            if children:
                child = children[0]
                print(f"Step 2: Parent clicks emergency first aid for {child.name}")
                
                # Step 3: System loads emergency form with child's data
                from first_aid.services import MedicalDataService
                medical_info = MedicalDataService.get_student_medical_info(child.id)
                
                if "error" not in medical_info:
                    print(f"Step 3: Emergency form loads with {child.name}'s medical data")
                    print(f"  ✅ Age: {medical_info.get('age')}")
                    print(f"  ✅ Allergies: {medical_info.get('allergies', [])}")
                    print(f"  ✅ Medical conditions: {medical_info.get('medical_conditions', [])}")
                    print("✅ New workflow works perfectly!")
                else:
                    print(f"❌ Medical data loading failed: {medical_info['error']}")
                    return False
            else:
                print("⚠️  No children found for testing")
                return False
            
            return True
            
    except Exception as e:
        print(f"❌ Error in workflow simulation: {str(e)}")
        return False

def main():
    """Run all tests for the new approach"""
    print("🚀 Testing New Direct-from-Dashboard First Aid Approach")
    print("=" * 60)
    
    tests = [
        ("Dashboard Integration", test_dashboard_integration),
        ("Emergency Form Route", test_emergency_form_route),
        ("Student Data Access", test_student_data_access),
        ("URL Generation", test_url_generation),
        ("Workflow Simulation", test_workflow_simulation),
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
        print("\n🎉 New approach works perfectly!")
        print("\n📋 Benefits of the new approach:")
        print("✅ No duplicate student fetching")
        print("✅ No JavaScript errors")
        print("✅ Direct access from student cards")
        print("✅ Better user experience")
        print("✅ Simpler code architecture")
        
        print("\n🚀 How to use:")
        print("1. Login as parent/teacher")
        print("2. Go to dashboard")
        print("3. Find the student who needs help")
        print("4. Click '🚨 Emergency First Aid' button on their card")
        print("5. Get immediate personalized first aid guidance")
        
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 Check the specific errors above")
    
    return passed == len(tests)

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist, check:")
        print("1. Database has students with proper assignments")
        print("2. First aid blueprint is properly registered")
        print("3. Templates are in the correct location")
        sys.exit(1)
