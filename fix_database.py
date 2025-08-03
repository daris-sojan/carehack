#!/usr/bin/env python3
"""
Complete database fix script that will recreate the database with the correct schema
including the phone field for parents.
"""

from app import app, db
from populate_db import populate_database
import sys

def fix_database():
    """Completely recreate the database with the correct schema"""
    with app.app_context():
        try:
            print("🔄 Starting database fix...")
            print("⚠️  This will delete all existing data and recreate the database.")
            
            # Ask for confirmation
            response = input("Do you want to continue? (y/N): ").lower().strip()
            if response != 'y' and response != 'yes':
                print("❌ Operation cancelled.")
                return False
            
            print("\n1️⃣ Dropping all existing tables...")
            db.drop_all()
            print("✅ All tables dropped successfully!")
            
            print("\n2️⃣ Creating new tables with updated schema...")
            db.create_all()
            print("✅ New tables created successfully!")
            
            print("\n3️⃣ Populating database with sample data...")
            populate_database()
            print("✅ Database populated successfully!")
            
            print("\n🎉 Database fix completed successfully!")
            print("\nThe database now includes:")
            print("- ✅ Phone field for parents")
            print("- ✅ Notification table")
            print("- ✅ All sample data with phone numbers")
            print("- ✅ Fixed schema for all models")
            
            print("\n🚀 You can now run the application with: python app.py")
            return True
            
        except Exception as e:
            print(f"\n❌ Error fixing database: {str(e)}")
            return False

def quick_fix():
    """Quick fix without confirmation - for automated use"""
    with app.app_context():
        try:
            print("🔄 Quick database fix in progress...")
            db.drop_all()
            db.create_all()
            populate_database()
            print("✅ Quick fix completed!")
            return True
        except Exception as e:
            print(f"❌ Quick fix failed: {str(e)}")
            return False

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--quick':
        success = quick_fix()
    else:
        success = fix_database()
    
    if not success:
        sys.exit(1)
