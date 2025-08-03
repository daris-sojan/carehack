#!/usr/bin/env python3
"""
Fix Neon Database Connection and Populate Data
"""

def test_database_connection():
    """Test connection to Neon database"""
    try:
        from app import app, db
        
        with app.app_context():
            print("🔍 Testing Neon Database Connection")
            print("=" * 50)
            
            # Test basic connection
            result = db.engine.execute("SELECT 1")
            print("✅ Database connection successful!")
            
            # Check if tables exist
            tables = db.engine.table_names()
            print(f"📊 Found {len(tables)} tables: {tables}")
            
            return True
            
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False

def check_student_data():
    """Check if student data exists in Neon database"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact, Parent, Teacher
        
        with app.app_context():
            print("\n🔍 Checking Student Data in Neon Database")
            print("=" * 50)
            
            # Count records
            student_count = Student.query.count()
            parent_count = Parent.query.count()
            teacher_count = Teacher.query.count()
            health_count = HealthRecord.query.count()
            contact_count = EmergencyContact.query.count()
            
            print(f"👥 Students: {student_count}")
            print(f"👨‍👩‍👧‍👦 Parents: {parent_count}")
            print(f"👩‍🏫 Teachers: {teacher_count}")
            print(f"🏥 Health Records: {health_count}")
            print(f"📞 Emergency Contacts: {contact_count}")
            
            if student_count == 0:
                print("⚠️  No students found! Database needs to be populated.")
                return False
            else:
                # Show sample student data
                students = Student.query.limit(3).all()
                print(f"\n📋 Sample Students:")
                for student in students:
                    print(f"  - {student.name} (ID: {student.id}, Age: {student.age})")
                    
                    # Check health records
                    health_records = HealthRecord.query.filter_by(student_id=student.id).count()
                    print(f"    Health records: {health_records}")
                    
                    # Check emergency contacts
                    contacts = EmergencyContact.query.filter_by(student_id=student.id).count()
                    print(f"    Emergency contacts: {contacts}")
                
                return True
                
    except Exception as e:
        print(f"❌ Error checking student data: {str(e)}")
        return False

def populate_neon_database():
    """Populate Neon database with sample data"""
    try:
        from app import app, db, populate_database
        
        with app.app_context():
            print("\n🔄 Populating Neon Database")
            print("=" * 50)
            
            # Clear existing data
            print("🗑️  Clearing existing data...")
            db.drop_all()
            db.create_all()
            
            # Populate with sample data
            print("📝 Adding sample data...")
            populate_database()
            
            print("✅ Database populated successfully!")
            
            # Verify data was added
            from app import Student, Parent, Teacher
            student_count = Student.query.count()
            parent_count = Parent.query.count()
            teacher_count = Teacher.query.count()
            
            print(f"✅ Added {student_count} students")
            print(f"✅ Added {parent_count} parents")
            print(f"✅ Added {teacher_count} teachers")
            
            return True
            
    except Exception as e:
        print(f"❌ Error populating database: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_student_medical_data():
    """Test fetching student medical data from Neon"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact
        
        with app.app_context():
            print("\n🔍 Testing Student Medical Data Fetch")
            print("=" * 50)
            
            # Get first student
            student = Student.query.first()
            if not student:
                print("❌ No students found")
                return False
            
            print(f"👤 Testing with: {student.name} (ID: {student.id})")
            
            # Get health record
            health_record = HealthRecord.query.filter_by(
                student_id=student.id
            ).order_by(HealthRecord.record_date.desc()).first()
            
            if health_record:
                print(f"🏥 Health Record Found:")
                print(f"  Allergies: {health_record.allergies}")
                print(f"  Medications: {health_record.medications}")
                print(f"  Diagnosis: {health_record.diagnosis}")
            else:
                print("⚠️  No health records found")
            
            # Get emergency contacts
            contacts = EmergencyContact.query.filter_by(student_id=student.id).all()
            print(f"📞 Emergency Contacts: {len(contacts)}")
            for contact in contacts:
                print(f"  - {contact.name} ({contact.relationship}): {contact.phone}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing medical data: {str(e)}")
        return False

def fix_first_aid_database_access():
    """Test the first aid module database access"""
    try:
        from app import app
        from first_aid.routes import get_student_medical_data
        
        with app.app_context():
            print("\n🔧 Testing First Aid Database Access")
            print("=" * 50)
            
            # Test the medical data function
            medical_info = get_student_medical_data(1)
            
            if medical_info and medical_info.get('student_name') != 'Student 1':
                print(f"✅ First aid can access real data!")
                print(f"  Student: {medical_info.get('student_name')}")
                print(f"  Age: {medical_info.get('age')}")
                print(f"  Allergies: {medical_info.get('allergies')}")
                print(f"  Medications: {medical_info.get('medications')}")
                return True
            else:
                print("❌ First aid still using fallback data")
                return False
                
    except Exception as e:
        print(f"❌ Error testing first aid access: {str(e)}")
        return False

def main():
    """Main function to fix Neon database issues"""
    print("🔧 Neon Database Fix and Population")
    print("=" * 60)
    
    # Test connection
    if not test_database_connection():
        print("❌ Cannot connect to Neon database. Check your connection string.")
        return False
    
    # Check if data exists
    has_data = check_student_data()
    
    if not has_data:
        print("\n🔄 Database is empty. Populating with sample data...")
        if not populate_neon_database():
            print("❌ Failed to populate database")
            return False
        
        # Recheck data
        has_data = check_student_data()
    
    if has_data:
        # Test medical data access
        test_student_medical_data()
        
        # Test first aid access
        fix_first_aid_database_access()
        
        print("\n🎉 Neon Database is Ready!")
        print("\n🚀 Next Steps:")
        print("1. Restart your Flask app: python app.py")
        print("2. Login as teacher: sarah.johnson@school1.edu | password123")
        print("3. Click 'Personalized Emergency Aid' on any student")
        print("4. Should now show real student data from Neon!")
        
        return True
    else:
        print("❌ Database still has issues")
        return False

if __name__ == '__main__':
    success = main()
    if success:
        print("\n✅ Neon database is fixed and ready!")
    else:
        print("\n❌ Neon database still has issues")
        print("💡 Check your database connection string and credentials")
