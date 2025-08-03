#!/usr/bin/env python3
"""
Quick database population script for testing First Aid module
"""

def quick_populate():
    """Quickly populate database with minimal test data"""
    try:
        from app import app, db, Parent, Teacher, Student, School
        from werkzeug.security import generate_password_hash
        import random
        
        with app.app_context():
            print("🚀 Quick Database Population")
            print("=" * 40)
            
            # Check if data already exists
            if Student.query.count() > 0:
                print("✅ Database already has students!")
                return True
            
            print("📝 Creating test data...")
            
            # Create a test school
            school = School(
                id=1,
                name="Test Elementary School",
                address="123 Test Street, Test City"
            )
            db.session.add(school)
            
            # Create test parents
            parents_data = [
                ("john_smith", "john_smith@email.com"),
                ("mary_jones", "mary_jones@email.com"),
                ("david_brown", "david_brown@email.com")
            ]
            
            parents = []
            for i, (username, email) in enumerate(parents_data, 1):
                parent = Parent(
                    id=i,
                    username=username,
                    email=email,
                    password_hash=generate_password_hash("password123"),
                    phone=f"555-{100+i:03d}-{1000+i:04d}"
                )
                parents.append(parent)
                db.session.add(parent)
                print(f"  Created parent: {username}")
            
            # Create test teachers
            teachers_data = [
                ("Sarah Johnson", "sarah.johnson@school1.edu", "Mathematics"),
                ("Mike Wilson", "mike.wilson@school1.edu", "Science"),
                ("Lisa Davis", "lisa.davis@school1.edu", "English")
            ]
            
            teachers = []
            for i, (name, email, subject) in enumerate(teachers_data, 1):
                teacher = Teacher(
                    id=i,
                    name=name,
                    email=email,
                    password_hash=generate_password_hash("password123"),
                    subject=subject,
                    school_id=1
                )
                teachers.append(teacher)
                db.session.add(teacher)
                print(f"  Created teacher: {name}")
            
            # Create test students
            students_data = [
                ("Emma Smith", 8, 1, 1),    # Parent 1, Teacher 1
                ("Liam Smith", 10, 1, 2),   # Parent 1, Teacher 2
                ("Olivia Jones", 7, 2, 1),  # Parent 2, Teacher 1
                ("Noah Jones", 9, 2, 3),    # Parent 2, Teacher 3
                ("Ava Brown", 8, 3, 2),     # Parent 3, Teacher 2
                ("William Brown", 11, 3, 3) # Parent 3, Teacher 3
            ]
            
            for i, (name, age, parent_id, teacher_id) in enumerate(students_data, 1):
                student = Student(
                    id=i,
                    name=name,
                    age=age,
                    parent_id=parent_id,
                    teacher_id=teacher_id
                )
                db.session.add(student)
                print(f"  Created student: {name} (Parent: {parents[parent_id-1].username}, Teacher: {teachers[teacher_id-1].name})")
            
            # Commit all changes
            db.session.commit()
            
            print("\n✅ Quick population completed!")
            print(f"   - Created {len(parents)} parents")
            print(f"   - Created {len(teachers)} teachers") 
            print(f"   - Created {len(students_data)} students")
            
            return True
            
    except Exception as e:
        print(f"❌ Error during quick population: {str(e)}")
        db.session.rollback()
        return False

def verify_population():
    """Verify the population was successful"""
    try:
        from app import app, Student, Parent, Teacher
        
        with app.app_context():
            print("\n🔍 Verification")
            print("=" * 40)
            
            # Check counts
            student_count = Student.query.count()
            parent_count = Parent.query.count()
            teacher_count = Teacher.query.count()
            
            print(f"Students: {student_count}")
            print(f"Parents: {parent_count}")
            print(f"Teachers: {teacher_count}")
            
            # Check assignments
            print("\n👥 Student Assignments:")
            students = Student.query.all()
            for student in students:
                parent_name = student.parent.username if student.parent else "None"
                teacher_name = student.teacher.name if student.teacher else "None"
                print(f"  {student.name}: Parent={parent_name}, Teacher={teacher_name}")
            
            return student_count > 0 and parent_count > 0 and teacher_count > 0
            
    except Exception as e:
        print(f"❌ Error during verification: {str(e)}")
        return False

def test_first_aid_access():
    """Test first aid access with the new data"""
    try:
        from app import app
        from first_aid.services import MedicalDataService
        
        with app.app_context():
            print("\n🧪 Testing First Aid Access")
            print("=" * 40)
            
            # Test with first student
            result = MedicalDataService.get_student_medical_info(1)
            
            if "error" not in result:
                print("✅ First Aid can access student data!")
                print(f"  Student: {result.get('student_name')}")
                print(f"  Age: {result.get('age')}")
                return True
            else:
                print(f"❌ First Aid access failed: {result['error']}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing first aid: {str(e)}")
        return False

def main():
    """Main function"""
    print("🚀 CareHack Quick Database Setup")
    print("=" * 50)
    
    # Step 1: Populate database
    if not quick_populate():
        print("\n❌ Population failed!")
        return False
    
    # Step 2: Verify population
    if not verify_population():
        print("\n❌ Verification failed!")
        return False
    
    # Step 3: Test first aid access
    if not test_first_aid_access():
        print("\n❌ First aid test failed!")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 SUCCESS: Database is ready for First Aid testing!")
    print("=" * 50)
    
    print("\n🔑 Login Credentials:")
    print("  Parents:")
    print("    john_smith | password123")
    print("    mary_jones | password123")
    print("    david_brown | password123")
    print("  Teachers:")
    print("    sarah.johnson@school1.edu | password123")
    print("    mike.wilson@school1.edu | password123")
    print("    lisa.davis@school1.edu | password123")
    
    print("\n📋 Next Steps:")
    print("1. Start the app: python app.py")
    print("2. Login as a parent")
    print("3. Click 'Emergency First Aid'")
    print("4. Select a student and test the emergency assessment")
    
    return True

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist, try:")
        print("1. python fix_database.py")
        print("2. python populate_db.py")
        sys.exit(1)
