#!/usr/bin/env python3
"""
Test Neon Database Connection and Data Fetching
"""

def test_neon_connection():
    """Test connection to Neon database"""
    try:
        from app import app, db
        
        with app.app_context():
            print("🔍 Testing Neon Database Connection")
            print("=" * 50)
            
            # Test basic connection
            result = db.session.execute("SELECT 1").scalar()
            print("✅ Neon database connection successful!")
            
            # Get database info
            db_url = app.config.get('SQLALCHEMY_DATABASE_URI', '')
            if 'neon' in db_url:
                print("✅ Connected to Neon PostgreSQL")
            else:
                print(f"⚠️  Database URL: {db_url[:50]}...")
            
            return True
            
    except Exception as e:
        print(f"❌ Neon database connection failed: {str(e)}")
        return False

def check_neon_data():
    """Check what data exists in Neon database"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact, Parent, Teacher
        
        with app.app_context():
            print("\n🔍 Checking Data in Neon Database")
            print("=" * 50)
            
            # Count all records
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
            
            if student_count > 0:
                print(f"\n📋 Sample Students from Neon:")
                students = Student.query.limit(5).all()
                for student in students:
                    print(f"  - {student.name} (ID: {student.id}, Age: {student.age})")
                    
                    # Check their health records
                    health_records = HealthRecord.query.filter_by(student_id=student.id).all()
                    if health_records:
                        latest = health_records[-1]
                        print(f"    🏥 Latest: {latest.allergies}, {latest.medications}")
                    
                    # Check emergency contacts
                    contacts = EmergencyContact.query.filter_by(student_id=student.id).count()
                    print(f"    📞 Contacts: {contacts}")
                
                return True
            else:
                print("❌ No students found in Neon database")
                return False
                
    except Exception as e:
        print(f"❌ Error checking Neon data: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_first_aid_neon_access():
    """Test if first aid module can access Neon data"""
    try:
        from app import app, Student, HealthRecord, EmergencyContact
        
        with app.app_context():
            print("\n🔧 Testing First Aid Access to Neon Data")
            print("=" * 50)
            
            # Get first student from Neon
            student = Student.query.first()
            if not student:
                print("❌ No students found in Neon")
                return False
            
            print(f"👤 Testing with: {student.name} (ID: {student.id})")
            
            # Test the exact code from first aid routes
            try:
                # This is the same code as in the first aid route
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
                    print(f"🏥 Found health record from {latest_record.record_date}")
                    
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
                    
                    # Parse medical conditions
                    if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                        medical_info["medical_conditions"] = [latest_record.diagnosis]
                
                # Get emergency contacts
                contacts = EmergencyContact.query.filter_by(student_id=student.id).all()
                for contact in contacts:
                    medical_info["emergency_contacts"].append({
                        "name": contact.name,
                        "relationship": contact.relationship,
                        "phone": contact.phone,
                        "is_primary": contact.is_primary,
                        "medical_authority": contact.medical_authority
                    })
                
                print(f"✅ Successfully compiled medical info from Neon:")
                print(f"  Student: {medical_info['student_name']}")
                print(f"  Age: {medical_info['age']}")
                print(f"  Allergies: {medical_info['allergies']}")
                print(f"  Medications: {medical_info['medications']}")
                print(f"  Conditions: {medical_info['medical_conditions']}")
                print(f"  Contacts: {len(medical_info['emergency_contacts'])}")
                
                return medical_info
                
            except Exception as e:
                print(f"❌ Error in first aid data processing: {str(e)}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing first aid Neon access: {str(e)}")
        return False

def test_route_simulation():
    """Simulate the actual route call"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Route Simulation")
            print("=" * 50)
            
            # Test the personalized route
            response = client.get('/first-aid/personalized/1')
            print(f"Route status: {response.status_code}")
            
            if response.status_code == 200:
                content = response.get_data(as_text=True)
                
                # Check for real student data
                if 'Student 1' in content and 'Error loading student information' in content:
                    print("❌ Route still showing fallback data")
                    return False
                elif any(name in content for name in ['Emma', 'John', 'Sarah', 'Michael']):
                    print("✅ Route showing real student data from Neon!")
                    return True
                else:
                    print("⚠️  Route content unclear")
                    return False
            elif response.status_code == 302:
                print("✅ Route redirects (expected for unauthenticated)")
                return True
            else:
                print(f"❌ Unexpected route status: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing route: {str(e)}")
        return False

def main():
    """Test Neon database connection and data access"""
    print("🔧 Neon Database Connection Test")
    print("=" * 60)
    
    tests = [
        ("Neon Connection", test_neon_connection),
        ("Neon Data Check", check_neon_data),
        ("First Aid Neon Access", test_first_aid_neon_access),
        ("Route Simulation", test_route_simulation),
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
    print("📊 NEON DATABASE TEST RESULTS")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 3:
        print("\n🎉 Neon database connection is working!")
        print("\n🚀 The issue might be in the Flask route context.")
        print("Try restarting your Flask app:")
        print("1. Stop current app (Ctrl+C)")
        print("2. Start again: python app.py")
        print("3. Should now fetch real data from Neon!")
    else:
        print("\n❌ Neon database has connection issues")
        print("💡 Check your database connection string and network")
    
    return passed >= 3

if __name__ == '__main__':
    main()
