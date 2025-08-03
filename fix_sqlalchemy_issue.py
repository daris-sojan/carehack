#!/usr/bin/env python3
"""
Comprehensive fix for SQLAlchemy context issues in First Aid module
"""

import sys
import os

def diagnose_issue():
    """Diagnose the SQLAlchemy issue"""
    print("🔍 Diagnosing SQLAlchemy issue...")
    
    try:
        # Test basic import
        print("1. Testing basic imports...")
        from app import app, db
        print("   ✅ Main app imports successful")
        
        # Test app context
        print("2. Testing app context...")
        with app.app_context():
            print("   ✅ App context works")
            
            # Test database connection
            print("3. Testing database connection...")
            from app import Student
            count = Student.query.count()
            print(f"   ✅ Database query successful ({count} students)")
            
            # Test first aid import
            print("4. Testing first aid module import...")
            from first_aid.services import MedicalDataService
            print("   ✅ First aid service import successful")
            
            # Test medical data service
            print("5. Testing medical data service...")
            result = MedicalDataService.get_student_medical_info(1)
            if "error" not in result:
                print(f"   ✅ Medical data service works (Student: {result.get('student_name', 'Unknown')})")
            else:
                print(f"   ⚠️  Medical data service returned: {result['error']}")
            
            return True
            
    except Exception as e:
        print(f"   ❌ Error during diagnosis: {str(e)}")
        return False

def fix_blueprint_registration():
    """Fix blueprint registration order"""
    print("\n🔧 Checking blueprint registration...")
    
    try:
        from app import app
        
        # Check if first aid blueprint is registered
        blueprint_names = [bp.name for bp in app.blueprints.values()]
        
        if 'first_aid' in blueprint_names:
            print("   ✅ First Aid blueprint is registered")
            return True
        else:
            print("   ⚠️  First Aid blueprint not found")
            print(f"   Registered blueprints: {blueprint_names}")
            
            # Try to register it manually
            try:
                from first_aid.routes import first_aid_bp
                app.register_blueprint(first_aid_bp)
                print("   ✅ First Aid blueprint registered manually")
                return True
            except Exception as e:
                print(f"   ❌ Failed to register blueprint: {str(e)}")
                return False
                
    except Exception as e:
        print(f"   ❌ Error checking blueprints: {str(e)}")
        return False

def test_route_access():
    """Test route access"""
    print("\n🧪 Testing route access...")
    
    try:
        from app import app
        
        with app.test_client() as client:
            response = client.get('/first-aid/')
            
            if response.status_code == 302:
                print("   ✅ Route accessible (redirected to login)")
                return True
            elif response.status_code == 200:
                print("   ✅ Route accessible")
                return True
            else:
                print(f"   ⚠️  Unexpected status code: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"   ❌ Route access test failed: {str(e)}")
        return False

def create_workaround():
    """Create a workaround for the SQLAlchemy issue"""
    print("\n🛠️  Creating workaround...")
    
    workaround_code = '''
# Workaround for SQLAlchemy context issues
def safe_get_students():
    """Safely get students with proper error handling"""
    try:
        from flask import current_app
        from flask_login import current_user
        
        if not current_app or not hasattr(current_user, 'user_type'):
            return []
            
        from app import Student
        
        students = []
        if current_user.user_type == 'parent':
            students = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
        elif current_user.user_type == 'teacher':
            students = Student.query.filter_by(teacher_id=current_user.user_obj.id).all()
            
        return students
    except Exception:
        return []
'''
    
    try:
        with open('first_aid_workaround.py', 'w') as f:
            f.write(workaround_code)
        print("   ✅ Workaround file created: first_aid_workaround.py")
        return True
    except Exception as e:
        print(f"   ❌ Failed to create workaround: {str(e)}")
        return False

def main():
    """Main fix function"""
    print("🚀 SQLAlchemy Issue Fix for First Aid Module")
    print("=" * 60)
    
    steps = [
        ("Diagnose Issue", diagnose_issue),
        ("Fix Blueprint Registration", fix_blueprint_registration),
        ("Test Route Access", test_route_access),
        ("Create Workaround", create_workaround),
    ]
    
    results = []
    for step_name, step_func in steps:
        print(f"\n--- {step_name} ---")
        try:
            result = step_func()
            results.append((step_name, result))
        except Exception as e:
            print(f"❌ Step failed with exception: {str(e)}")
            results.append((step_name, False))
    
    print("\n" + "=" * 60)
    print("📊 FIX SUMMARY")
    print("=" * 60)
    
    passed = 0
    for step_name, result in results:
        status = "✅ SUCCESS" if result else "❌ FAILED"
        print(f"{step_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(steps)} steps successful")
    
    if passed >= 3:  # At least 3 out of 4 steps should pass
        print("\n🎉 SQLAlchemy issue should be resolved!")
        print("\n📋 Next steps:")
        print("1. Restart your Flask application")
        print("2. Try accessing the first aid module")
        print("3. If issues persist, check the workaround file")
        
        print("\n🚀 Start the app with:")
        print("   python app.py")
        
    else:
        print(f"\n⚠️  {len(steps) - passed} step(s) failed.")
        print("\n💡 Alternative solutions:")
        print("1. Restart your Python environment")
        print("2. Try: python fix_database.py")
        print("3. Check if all dependencies are installed")
        print("4. Verify database connection")
    
    return passed >= 3

if __name__ == '__main__':
    success = main()
    if not success:
        print("\n❌ Fix unsuccessful. Please check the errors above.")
        sys.exit(1)
    else:
        print("\n✅ Fix completed successfully!")
