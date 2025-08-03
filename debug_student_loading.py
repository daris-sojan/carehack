#!/usr/bin/env python3
"""
Debug script to compare dashboard vs first aid student loading
"""

def test_dashboard_query():
    """Test the exact query used by the main dashboard"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("🔍 Testing Dashboard Query Logic")
            print("=" * 50)
            
            # Get all parents
            parents = Parent.query.all()
            print(f"Total parents in database: {len(parents)}")
            
            for parent in parents:
                print(f"\nParent: {parent.username} (ID: {parent.id})")
                
                # This is the EXACT query from dashboard route
                children = Student.query.filter_by(parent_id=parent.id).all()
                print(f"  Dashboard query result: {len(children)} children")
                
                for child in children:
                    print(f"    - {child.name} (ID: {child.id}, Parent ID: {child.parent_id})")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing dashboard query: {str(e)}")
        return False

def test_first_aid_query():
    """Test the query used by first aid module"""
    try:
        from app import app, Student, Parent
        from first_aid.services import MedicalDataService
        
        with app.app_context():
            print("\n🔍 Testing First Aid Query Logic")
            print("=" * 50)
            
            # Get all parents
            parents = Parent.query.all()
            
            for parent in parents:
                print(f"\nParent: {parent.username} (ID: {parent.id})")
                
                # Test the first aid query (same as dashboard)
                students = Student.query.filter_by(parent_id=parent.id).all()
                print(f"  First aid query result: {len(students)} students")
                
                for student in students:
                    print(f"    - {student.name} (ID: {student.id})")
                    
                    # Test medical data service
                    medical_info = MedicalDataService.get_student_medical_info(student.id)
                    if "error" not in medical_info:
                        print(f"      Medical data: ✅ {medical_info.get('student_name')}")
                    else:
                        print(f"      Medical data: ❌ {medical_info['error']}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing first aid query: {str(e)}")
        return False

def test_user_simulation():
    """Simulate the user login process"""
    try:
        from app import app, Parent
        
        with app.app_context():
            print("\n🔍 Testing User Login Simulation")
            print("=" * 50)
            
            # Get the first parent (john_smith)
            parent = Parent.query.filter_by(username='john_smith').first()
            
            if not parent:
                print("❌ john_smith parent not found!")
                return False
            
            print(f"Found parent: {parent.username} (ID: {parent.id})")
            
            # Simulate what happens when user logs in
            from app import Student
            children = Student.query.filter_by(parent_id=parent.id).all()
            
            print(f"Children for {parent.username}: {len(children)}")
            for child in children:
                print(f"  - {child.name} (Age: {child.age})")
            
            return len(children) > 0
            
    except Exception as e:
        print(f"❌ Error in user simulation: {str(e)}")
        return False

def test_flask_context():
    """Test Flask app context issues"""
    try:
        from app import app
        
        print("\n🔍 Testing Flask Context")
        print("=" * 50)
        
        # Test without app context
        try:
            from app import Student
            count = Student.query.count()
            print("❌ Query worked without app context - this shouldn't happen!")
        except Exception as e:
            print("✅ Query failed without app context (expected)")
        
        # Test with app context
        with app.app_context():
            from app import Student
            count = Student.query.count()
            print(f"✅ Query worked with app context: {count} students")
            
        return True
        
    except Exception as e:
        print(f"❌ Error testing Flask context: {str(e)}")
        return False

def main():
    """Run all debug tests"""
    print("🚀 Student Loading Debug Analysis")
    print("=" * 60)
    
    tests = [
        ("Dashboard Query", test_dashboard_query),
        ("First Aid Query", test_first_aid_query),
        ("User Simulation", test_user_simulation),
        ("Flask Context", test_flask_context),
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
    print("📊 DEBUG SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! The issue might be in the Flask app context.")
        print("\n💡 Suggestions:")
        print("1. Check the Flask app logs when accessing first aid")
        print("2. Ensure you're logged in as the same user")
        print("3. Try refreshing the first aid page")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 This helps identify where the issue is occurring.")
    
    return passed == len(tests)

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 Next steps:")
        print("1. Check the debug output above")
        print("2. Start the app and check console logs")
        print("3. Try the first aid debug endpoint: /first-aid/debug")
        sys.exit(1)
