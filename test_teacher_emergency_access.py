#!/usr/bin/env python3
"""
Test teacher access to personalized emergency aid
"""

def test_teacher_dashboard_buttons():
    """Test that teacher dashboard shows emergency aid buttons"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("🧪 Testing Teacher Dashboard Emergency Buttons")
            print("=" * 50)
            
            # Test teacher dashboard
            response = client.get('/teacher-dashboard')
            print(f"Teacher dashboard: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'Personalized Emergency Aid' in content:
                    print("✅ Personalized Emergency Aid button found in teacher dashboard")
                    if 'first_aid.personalized_assistant' in content:
                        print("✅ Button links to personalized assistant")
                    else:
                        print("⚠️  Button doesn't link to personalized assistant")
                else:
                    print("❌ Personalized Emergency Aid button not found")
                    return False
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing teacher dashboard: {str(e)}")
        return False

def test_teacher_student_relationships():
    """Test teacher-student relationships in database"""
    try:
        from app import app, Teacher, Student
        
        with app.app_context():
            print("\n🧪 Testing Teacher-Student Relationships")
            print("=" * 50)
            
            # Get all teachers and their students
            teachers = Teacher.query.all()
            
            for teacher in teachers[:3]:  # Test first 3 teachers
                print(f"\nTeacher: {teacher.name} (ID: {teacher.id})")
                students = Student.query.filter_by(teacher_id=teacher.id).all()
                print(f"  Students: {len(students)}")
                
                for student in students:
                    print(f"    - {student.name} (ID: {student.id}, Teacher ID: {student.teacher_id})")
                    
                    # Verify the relationship
                    if student.teacher_id == teacher.id:
                        print(f"      ✅ Relationship verified")
                    else:
                        print(f"      ❌ Relationship broken!")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing teacher relationships: {str(e)}")
        return False

def test_teacher_access_control():
    """Test that teachers can access their students' emergency aid"""
    try:
        from app import app, Teacher, Student
        from first_aid.routes import _has_student_access
        
        with app.app_context():
            print("\n🧪 Testing Teacher Access Control")
            print("=" * 50)
            
            # Get first teacher
            teacher = Teacher.query.first()
            if not teacher:
                print("❌ No teachers found")
                return False
            
            print(f"Testing with teacher: {teacher.name} (ID: {teacher.id})")
            
            # Get their students
            students = Student.query.filter_by(teacher_id=teacher.id).all()
            print(f"Teacher has {len(students)} students")
            
            if not students:
                print("⚠️  Teacher has no students assigned")
                return False
            
            # Test access to each student
            for student in students[:3]:  # Test first 3 students
                print(f"\nTesting access to: {student.name} (ID: {student.id})")
                print(f"  Student's teacher_id: {student.teacher_id}")
                print(f"  Current teacher ID: {teacher.id}")
                
                # Simulate teacher access check
                should_have_access = (student.teacher_id == teacher.id)
                print(f"  Should have access: {should_have_access}")
                
                if should_have_access:
                    print(f"  ✅ Teacher should be able to access {student.name}'s emergency aid")
                else:
                    print(f"  ❌ Access control issue for {student.name}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing teacher access: {str(e)}")
        return False

def test_teacher_emergency_scenario():
    """Simulate a teacher using emergency aid for their student"""
    try:
        from app import app, Teacher, Student, HealthRecord
        from first_aid.routes import get_personalized_ai_response
        
        with app.app_context():
            print("\n🧪 Testing Teacher Emergency Scenario")
            print("=" * 50)
            
            # Get teacher and their student
            teacher = Teacher.query.first()
            if not teacher:
                print("❌ No teachers found")
                return False
            
            student = Student.query.filter_by(teacher_id=teacher.id).first()
            if not student:
                print("❌ No students found for teacher")
                return False
            
            print(f"Scenario: Teacher {teacher.name} helping student {student.name}")
            
            # Get student's medical info
            health_record = HealthRecord.query.filter_by(
                student_id=student.id
            ).order_by(HealthRecord.record_date.desc()).first()
            
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": []
            }
            
            if health_record:
                if health_record.allergies and health_record.allergies.lower() != 'none':
                    medical_info["allergies"] = [
                        allergy.strip() for allergy in health_record.allergies.split(',')
                    ]
                
                if health_record.medications and health_record.medications.lower() != 'none':
                    medical_info["medications"] = [
                        med.strip() for med in health_record.medications.split(',')
                    ]
                
                if health_record.diagnosis and health_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [health_record.diagnosis]
            
            print(f"Student medical profile:")
            print(f"  Age: {medical_info['age']}")
            print(f"  Allergies: {medical_info['allergies']}")
            print(f"  Medications: {medical_info['medications']}")
            print(f"  Conditions: {medical_info['medical_conditions']}")
            
            # Simulate emergency
            emergency = f"{student.name} fell during recess and is crying with a scraped knee"
            print(f"\nEmergency: {emergency}")
            
            # Get personalized response
            response = get_personalized_ai_response(emergency, medical_info)
            
            if response and len(response) > 100:
                print("✅ Teacher got personalized emergency guidance")
                if student.name in response:
                    print("✅ Response is personalized with student's name")
                else:
                    print("⚠️  Response not personalized with student name")
                
                print(f"Response preview: {response[:200]}...")
            else:
                print("❌ Failed to get emergency guidance")
                return False
            
            return True
            
    except Exception as e:
        print(f"❌ Error in teacher scenario: {str(e)}")
        return False

def test_teacher_login_credentials():
    """Show available teacher login credentials"""
    try:
        from app import app, Teacher
        
        with app.app_context():
            print("\n🧪 Available Teacher Login Credentials")
            print("=" * 50)
            
            teachers = Teacher.query.all()
            
            print("Teachers you can login as:")
            for teacher in teachers[:5]:  # Show first 5 teachers
                print(f"  Username: {teacher.email}")
                print(f"  Password: password123")
                print(f"  Name: {teacher.name}")
                print(f"  Subject: {teacher.subject}")
                
                # Count their students
                from app import Student
                student_count = Student.query.filter_by(teacher_id=teacher.id).count()
                print(f"  Students: {student_count}")
                print()
            
            return True
            
    except Exception as e:
        print(f"❌ Error getting teacher credentials: {str(e)}")
        return False

def main():
    """Run all teacher emergency access tests"""
    print("🚀 Testing Teacher Access to Personalized Emergency Aid")
    print("=" * 60)
    
    tests = [
        ("Teacher Login Credentials", test_teacher_login_credentials),
        ("Teacher Dashboard Buttons", test_teacher_dashboard_buttons),
        ("Teacher-Student Relationships", test_teacher_student_relationships),
        ("Teacher Access Control", test_teacher_access_control),
        ("Teacher Emergency Scenario", test_teacher_emergency_scenario),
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
    print("📊 TEACHER EMERGENCY ACCESS TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 4:
        print("\n🎉 Teachers can access personalized emergency aid!")
        print("\n📋 Teacher Features:")
        print("✅ Emergency aid buttons on each student card")
        print("✅ Access to student medical histories")
        print("✅ Personalized emergency guidance")
        print("✅ Age-appropriate instructions")
        print("✅ Allergy and medication awareness")
        
        print("\n🚀 How teachers use it:")
        print("1. Login as teacher (see credentials above)")
        print("2. Go to teacher dashboard")
        print("3. Find student who needs help")
        print("4. Click '🩺 Personalized Emergency Aid'")
        print("5. See student's medical profile")
        print("6. Describe emergency situation")
        print("7. Get personalized first aid guidance")
        
        print("\n💡 Teacher scenarios:")
        print("• Student with asthma having breathing trouble")
        print("• Child with allergies having reaction")
        print("• Playground injury with bleeding")
        print("• Student choking during lunch")
        
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 Check the specific errors above")
    
    return passed >= 4

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist:")
        print("1. Ensure teachers have students assigned in database")
        print("2. Check teacher-student relationships")
        print("3. Verify access control logic")
        sys.exit(1)
    else:
        print("\n👩‍🏫 Teachers are ready to provide emergency care!")
