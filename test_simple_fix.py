#!/usr/bin/env python3
"""
Test the simple medical data fix
"""

def test_simple_medical_data():
    """Test the simplified medical data function"""
    try:
        from app import app
        from first_aid.routes import get_student_medical_data
        
        with app.app_context():
            print("🧪 Testing Simple Medical Data Fix")
            print("=" * 40)
            
            # Test with student ID 1
            medical_info = get_student_medical_data(1)
            
            if medical_info is not None:
                print("✅ Medical data loaded successfully!")
                print(f"Student: {medical_info.get('student_name')}")
                print(f"Age: {medical_info.get('age')}")
                print(f"Allergies: {medical_info.get('allergies')}")
                print(f"Medications: {medical_info.get('medications')}")
                print(f"Conditions: {medical_info.get('medical_conditions')}")
                print(f"Emergency contacts: {len(medical_info.get('emergency_contacts', []))}")
                
                # Check if we got real data
                if medical_info.get('student_name') != f"Student 1":
                    print("✅ Got real student data!")
                    return True
                else:
                    print("⚠️  Still using fallback data")
                    return False
            else:
                print("❌ Medical data function returned None")
                return False
                
    except Exception as e:
        print(f"❌ Error testing medical data: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Quick test"""
    print("🔧 Testing Simple Medical Data Fix")
    print("=" * 50)
    
    success = test_simple_medical_data()
    
    if success:
        print("\n🎉 Simple fix works!")
        print("\n🚀 Now restart your Flask app and try again:")
        print("1. Stop the current Flask app (Ctrl+C)")
        print("2. Start it again: python app.py")
        print("3. Login as teacher and try the emergency aid")
        print("4. Should now show real student data!")
    else:
        print("\n❌ Simple fix didn't work")
        print("💡 There may be a deeper issue with the database setup")
    
    return success

if __name__ == '__main__':
    main()
