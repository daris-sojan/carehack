#!/usr/bin/env python3
"""
Safe application startup script that ensures proper initialization order
"""

import sys
import os

def main():
    """Start the CareHack application with first aid module"""
    try:
        print("🚀 Starting CareHack with First Aid Module...")
        
        # Import and start the app
        from app import app, db
        
        print("✅ Application imported successfully!")
        
        # Ensure database tables exist
        with app.app_context():
            print("🔧 Checking database tables...")
            db.create_all()
            print("✅ Database tables ready!")
            
            # Check if first aid blueprint is registered
            blueprint_names = [bp.name for bp in app.blueprints.values()]
            if 'first_aid' in blueprint_names:
                print("✅ First Aid module loaded successfully!")
            else:
                print("⚠️  First Aid module not found in blueprints")
        
        print("\n🌟 CareHack is ready!")
        print("📋 Available features:")
        print("  - Parent/Teacher/Doctor dashboards")
        print("  - Health records management")
        print("  - Emergency first aid assistant")
        print("  - Vaccination tracking")
        print("  - Communication system")
        
        print(f"\n🌐 Starting server on http://localhost:5000")
        print("🔑 Sample login credentials:")
        print("  Parents: john_smith | password123")
        print("  Teachers: sarah.johnson@school1.edu | password123")
        print("  Doctors: dr.sarah.williams@hospital.com | password123")
        
        # Start the Flask development server
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Error starting application: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
