from app import app, db, Parent, Teacher, Doctor
from werkzeug.security import check_password_hash

def debug_login():
    with app.app_context():
        print("=== DEBUGGING LOGIN ===")
        
        # Test teacher login
        print("\n1. Testing Teacher Login:")
        teacher = Teacher.query.filter_by(email='sarah.johnson@lincoln.edu').first()
        if teacher:
            print(f"Found teacher: {teacher.name}")
            print(f"Teacher type: {type(teacher)}")
            print(f"Password check: {check_password_hash(teacher.password_hash, 'teacher123')}")
            print(f"Teacher ID: {teacher.id}")
        else:
            print("Teacher not found!")
        
        # Test doctor login
        print("\n2. Testing Doctor Login:")
        doctor = Doctor.query.filter_by(email='sarah.williams@pediatrics.com').first()
        if doctor:
            print(f"Found doctor: {doctor.name}")
            print(f"Doctor type: {type(doctor)}")
            print(f"Password check: {check_password_hash(doctor.password_hash, 'doctor123')}")
            print(f"Doctor ID: {doctor.id}")
        else:
            print("Doctor not found!")
        
        # Test parent login
        print("\n3. Testing Parent Login:")
        parent = Parent.query.filter_by(username='john_smith').first()
        if parent:
            print(f"Found parent: {parent.username}")
            print(f"Parent type: {type(parent)}")
            print(f"Password check: {check_password_hash(parent.password_hash, 'parent123')}")
            print(f"Parent ID: {parent.id}")
        else:
            print("Parent not found!")
        
        # Count all users
        print("\n4. User Counts:")
        print(f"Parents: {Parent.query.count()}")
        print(f"Teachers: {Teacher.query.count()}")
        print(f"Doctors: {Doctor.query.count()}")

if __name__ == '__main__':
    debug_login() 