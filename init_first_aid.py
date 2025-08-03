#!/usr/bin/env python3
"""
Initialize First Aid module with proper Flask app context
"""

def initialize_first_aid():
    """Initialize the first aid module with proper app context"""
    try:
        print("🔧 Initializing First Aid module...")
        
        # Import the main app first
        from app import app, db
        
        # Ensure we're in app context
        with app.app_context():
            print("✅ Flask app context established")
            
            # Test database connection
            try:
                from app import Student
                student_count = Student.query.count()
                print(f"✅ Database connection verified ({student_count} students)")
            except Exception as e:
                print(f"⚠️  Database connection issue: {str(e)}")
                return False
            
            # Test first aid service
            try:
                from first_aid.services import MedicalDataService
                # Test with a safe call
                result = MedicalDataService.get_student_medical_info(999)  # Non-existent student
                if "error" in result and "not found" in result["error"].lower():
                    print("✅ First Aid service initialized correctly")
                else:
                    print("⚠️  Unexpected first aid service response")
            except Exception as e:
                print(f"⚠️  First Aid service issue: {str(e)}")
                return False
            
            # Check blueprint registration
            blueprint_names = [bp.name for bp in app.blueprints.values()]
            if 'first_aid' in blueprint_names:
                print("✅ First Aid blueprint registered")
            else:
                print("⚠️  First Aid blueprint not found")
                return False
            
            print("🎉 First Aid module initialized successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Failed to initialize First Aid module: {str(e)}")
        return False

def test_first_aid_access():
    """Test accessing first aid routes"""
    try:
        print("\n🧪 Testing First Aid route access...")
        
        from app import app
        
        with app.test_client() as client:
            # Test main route
            response = client.get('/first-aid/')
            
            if response.status_code in [200, 302]:  # 200 = success, 302 = redirect to login
                print("✅ First Aid routes accessible")
                return True
            else:
                print(f"⚠️  Unexpected response code: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Route access test failed: {str(e)}")
        return False

def main():
    """Main initialization function"""
    print("🚀 CareHack First Aid Module Initialization")
    print("=" * 50)
    
    # Step 1: Initialize the module
    if not initialize_first_aid():
        print("\n❌ Initialization failed!")
        return False
    
    # Step 2: Test access
    if not test_first_aid_access():
        print("\n❌ Access test failed!")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 SUCCESS: First Aid module is ready!")
    print("=" * 50)
    
    print("\n📋 You can now:")
    print("1. Start the app: python app.py")
    print("2. Login as parent/teacher")
    print("3. Click 'Emergency First Aid' button")
    print("4. Use the emergency assessment tool")
    
    print("\n🔑 Sample credentials:")
    print("Parent: john_smith | password123")
    print("Teacher: sarah.johnson@school1.edu | password123")
    
    return True

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If you're still having issues, try:")
        print("1. python fix_database.py  # Reset database")
        print("2. python test_db_connection.py  # Test connection")
        sys.exit(1)
