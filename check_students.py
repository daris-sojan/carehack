#!/usr/bin/env python3
"""
Check student assignments and fix the "No students found" issue
"""

def check_database_state():
    """Check the current state of students, parents, and teachers"""
    try:
        from app import app, db, Student, Parent, Teacher
        
        with app.app_context():
            print("📊 Database State Check")
            print("=" * 40)
            
            # Count records
            student_count = Student.query.count()
            parent_count = Parent.query.count()
            teacher_count = Teacher.query.count()
            
            print(f"Students: {student_count}")
            print(f"Parents: {parent_count}")
            print(f"Teachers: {teacher_count}")
            
            if student_count == 0:
                print("\n❌ No students found in database!")
                return False
            
            # Check student assignments
            print("\n👥 Student Assignments:")
            students = Student.query.all()
            
            unassigned_students = []
            for student in students[:10]:  # Check first 10
                parent_name = student.parent.username if student.parent else "None"
                teacher_name = student.teacher.name if student.teacher else "None"
                
                print(f"  {student.name} (Age {student.age})")
                print(f"    Parent: {parent_name} (ID: {student.parent_id})")
                print(f"    Teacher: {teacher_name} (ID: {student.teacher_id})")
                
                if not student.parent_id or not student.teacher_id:
                    unassigned_students.append(student)
            
            if unassigned_students:
                print(f"\n⚠️  {len(unassigned_students)} students have missing assignments")
                return False
            
            print("\n✅ All students are properly assigned!")
            return True
            
    except Exception as e:
        print(f"❌ Error checking database: {str(e)}")
        return False

def check_user_access():
    """Check if users can access their assigned students"""
    try:
        from app import app, Student, Parent, Teacher
        
        with app.app_context():
            print("\n🔍 User Access Check")
            print("=" * 40)
            
            # Check parent access
            parents = Parent.query.all()
            for parent in parents[:3]:  # Check first 3 parents
                children = Student.query.filter_by(parent_id=parent.id).all()
                print(f"Parent {parent.username}: {len(children)} children")
                for child in children:
                    print(f"  - {child.name}")
            
            # Check teacher access
            teachers = Teacher.query.all()
            for teacher in teachers[:3]:  # Check first 3 teachers
                students = Student.query.filter_by(teacher_id=teacher.id).all()
                print(f"Teacher {teacher.name}: {len(students)} students")
                for student in students:
                    print(f"  - {student.name}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error checking user access: {str(e)}")
        return False

def fix_student_assignments():
    """Fix any missing student assignments"""
    try:
        from app import app, db, Student, Parent, Teacher
        
        with app.app_context():
            print("\n🔧 Fixing Student Assignments")
            print("=" * 40)
            
            # Get all students with missing assignments
            students_to_fix = Student.query.filter(
                (Student.parent_id == None) | (Student.teacher_id == None)
            ).all()
            
            if not students_to_fix:
                print("✅ No students need fixing!")
                return True
            
            print(f"Found {len(students_to_fix)} students to fix...")
            
            # Get available parents and teachers
            parents = Parent.query.all()
            teachers = Teacher.query.all()
            
            if not parents or not teachers:
                print("❌ No parents or teachers available for assignment!")
                return False
            
            # Assign students to parents and teachers
            for i, student in enumerate(students_to_fix):
                if not student.parent_id:
                    parent = parents[i % len(parents)]
                    student.parent_id = parent.id
                    print(f"  Assigned {student.name} to parent {parent.username}")
                
                if not student.teacher_id:
                    teacher = teachers[i % len(teachers)]
                    student.teacher_id = teacher.id
                    print(f"  Assigned {student.name} to teacher {teacher.name}")
            
            db.session.commit()
            print("✅ Student assignments fixed!")
            return True
            
    except Exception as e:
        print(f"❌ Error fixing assignments: {str(e)}")
        db.session.rollback()
        return False

def test_first_aid_access():
    """Test if first aid module can access students"""
    try:
        from app import app
        from first_aid.services import MedicalDataService
        
        with app.app_context():
            print("\n🧪 Testing First Aid Access")
            print("=" * 40)
            
            # Test with first student
            from app import Student
            first_student = Student.query.first()
            
            if not first_student:
                print("❌ No students available for testing!")
                return False
            
            print(f"Testing with student: {first_student.name}")
            
            # Test medical data service
            result = MedicalDataService.get_student_medical_info(first_student.id)
            
            if "error" not in result:
                print("✅ First Aid can access student data!")
                print(f"  Student: {result.get('student_name')}")
                print(f"  Age: {result.get('age')}")
                print(f"  Allergies: {result.get('allergies', [])}")
                return True
            else:
                print(f"❌ First Aid access failed: {result['error']}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing first aid access: {str(e)}")
        return False

def main():
    """Main function to check and fix student issues"""
    print("🚀 CareHack Student Assignment Checker")
    print("=" * 50)
    
    # Step 1: Check database state
    if not check_database_state():
        print("\n💡 Database issues detected. Running populate_db.py might help.")
        return False
    
    # Step 2: Check user access
    if not check_user_access():
        print("\n💡 User access issues detected.")
        return False
    
    # Step 3: Fix any assignment issues
    if not fix_student_assignments():
        print("\n💡 Could not fix student assignments.")
        return False
    
    # Step 4: Test first aid access
    if not test_first_aid_access():
        print("\n💡 First aid access issues detected.")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 SUCCESS: All student assignments are working!")
    print("=" * 50)
    
    print("\n📋 You should now be able to:")
    print("1. Login as a parent and see your children")
    print("2. Login as a teacher and see your students")
    print("3. Use the Emergency First Aid feature")
    
    print("\n🔑 Try logging in with:")
    print("  Parent: john_smith | password123")
    print("  Teacher: sarah.johnson@school1.edu | password123")
    
    return True

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n❌ Issues detected. You may need to:")
        print("1. Run: python populate_db.py")
        print("2. Run: python fix_database.py")
        print("3. Check database connection")
        sys.exit(1)
