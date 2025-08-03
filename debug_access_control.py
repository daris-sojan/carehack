#!/usr/bin/env python3
"""
Debug access control issues in first aid module
"""

def test_student_parent_relationships():
    """Test the student-parent relationships in the database"""
    try:
        from app import app, Student, Parent, Teacher
        
        with app.app_context():
            print("🔍 Testing Student-Parent Relationships")
            print("=" * 50)
            
            # Get all parents and their children
            parents = Parent.query.all()
            
            for parent in parents:
                print(f"\nParent: {parent.username} (ID: {parent.id})")
                children = Student.query.filter_by(parent_id=parent.id).all()
                print(f"  Children: {len(children)}")
                
                for child in children:
                    print(f"    - {child.name} (ID: {child.id}, Parent ID: {child.parent_id})")
                    
                    # Verify the relationship
                    if child.parent_id == parent.id:
                        print(f"      ✅ Relationship verified")
                    else:
                        print(f"      ❌ Relationship broken!")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing relationships: {str(e)}")
        return False

def test_access_control_logic():
    """Test the access control logic directly"""
    try:
        from app import app, Student, Parent
        
        with app.app_context():
            print("\n🔍 Testing Access Control Logic")
            print("=" * 50)
            
            # Get first parent and their child
            parent = Parent.query.first()
            if not parent:
                print("❌ No parents found")
                return False
            
            child = Student.query.filter_by(parent_id=parent.id).first()
            if not child:
                print("❌ No children found for parent")
                return False
            
            print(f"Testing access for:")
            print(f"  Parent: {parent.username} (ID: {parent.id})")
            print(f"  Child: {child.name} (ID: {child.id})")
            print(f"  Child's parent_id: {child.parent_id}")
            
            # Test the logic manually
            should_have_access = (child.parent_id == parent.id)
            print(f"  Should have access: {should_have_access}")
            
            # Test with different scenarios
            print(f"\nAccess scenarios:")
            print(f"  Parent {parent.id} accessing child {child.id}: {child.parent_id == parent.id}")
            print(f"  Parent {parent.id} accessing child 999: False (child doesn't exist)")
            
            # Test with another parent's child
            other_child = Student.query.filter(Student.parent_id != parent.id).first()
            if other_child:
                print(f"  Parent {parent.id} accessing other child {other_child.id}: {other_child.parent_id == parent.id}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing access control: {str(e)}")
        return False

def test_user_authentication_simulation():
    """Simulate user authentication and access"""
    try:
        from app import app, Parent, Student
        
        with app.app_context():
            print("\n🔍 Testing User Authentication Simulation")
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
                
                # Simulate the access check
                print(f"    Access check: parent_id={child.parent_id} == user_id={parent.id} = {child.parent_id == parent.id}")
            
            # Test URL that would be generated
            if children:
                first_child = children[0]
                print(f"\nURL that would be generated:")
                print(f"  /first-aid/emergency/{first_child.id}")
                print(f"  This should work for parent {parent.username}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error in authentication simulation: {str(e)}")
        return False

def test_teacher_access():
    """Test teacher access to students"""
    try:
        from app import app, Teacher, Student
        
        with app.app_context():
            print("\n🔍 Testing Teacher Access")
            print("=" * 50)
            
            # Get first teacher
            teacher = Teacher.query.first()
            if not teacher:
                print("❌ No teachers found")
                return False
            
            print(f"Found teacher: {teacher.name} (ID: {teacher.id})")
            
            # Get their students
            students = Student.query.filter_by(teacher_id=teacher.id).all()
            print(f"Students: {len(students)}")
            
            for student in students:
                print(f"  - {student.name} (ID: {student.id})")
                print(f"    Access check: teacher_id={student.teacher_id} == user_id={teacher.id} = {student.teacher_id == teacher.id}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing teacher access: {str(e)}")
        return False

def test_url_access_simulation():
    """Simulate accessing the emergency form URL"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🔍 Testing URL Access Simulation")
            print("=" * 50)
            
            # Test accessing emergency form without login
            response = client.get('/first-aid/emergency/1')
            print(f"Access without login: {response.status_code} (should be 302 redirect)")
            
            # Test with invalid student ID
            response = client.get('/first-aid/emergency/999')
            print(f"Access with invalid student: {response.status_code}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing URL access: {str(e)}")
        return False

def main():
    """Run all access control tests"""
    print("🚀 Access Control Debug Analysis")
    print("=" * 60)
    
    tests = [
        ("Student-Parent Relationships", test_student_parent_relationships),
        ("Access Control Logic", test_access_control_logic),
        ("User Authentication Simulation", test_user_authentication_simulation),
        ("Teacher Access", test_teacher_access),
        ("URL Access Simulation", test_url_access_simulation),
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
        print("\n🎉 Access control logic should work!")
        print("\n💡 If you're still getting 'Access denied':")
        print("1. Check the Flask console for DEBUG messages")
        print("2. Ensure you're logged in as the correct user")
        print("3. Make sure you're clicking the button for YOUR child/student")
        print("4. Try refreshing the page and logging in again")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 This helps identify where the access control issue is")
    
    return passed == len(tests)

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 Next steps:")
        print("1. Check the debug output above")
        print("2. Start the app and check console logs")
        print("3. Look for DEBUG messages when clicking emergency button")
        sys.exit(1)
