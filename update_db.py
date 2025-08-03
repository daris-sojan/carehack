#!/usr/bin/env python3
"""
Update database script to add phone field to Parent model
and fix any other schema issues.
"""

from app import app, db, Parent
from sqlalchemy import text
import random

def update_database():
    """Update the database schema to add missing fields"""
    with app.app_context():
        try:
            print("Checking database schema...")

            # Check if phone column exists in parent table
            try:
                result = db.engine.execute(text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name='parent' AND column_name='phone'
                """))

                phone_exists = result.fetchone() is not None
            except Exception as e:
                print(f"Error checking schema: {e}")
                phone_exists = False

            if not phone_exists:
                print("Adding phone column to parent table...")
                try:
                    db.engine.execute(text("ALTER TABLE parent ADD COLUMN phone VARCHAR(20)"))
                    print("Phone column added successfully!")

                    # Update existing parents with sample phone numbers
                    print("Adding sample phone numbers to existing parents...")
                    parents = Parent.query.all()
                    for i, parent in enumerate(parents):
                        parent.phone = f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
                    db.session.commit()
                    print(f"Updated {len(parents)} parent records with phone numbers.")

                except Exception as e:
                    print(f"Error adding phone column: {e}")
                    db.session.rollback()
                    return False
            else:
                print("Phone column already exists in parent table.")

            # Also ensure notification table exists
            try:
                print("Checking if notification table exists...")
                db.engine.execute(text("SELECT 1 FROM notification LIMIT 1"))
                print("Notification table exists.")
            except Exception:
                print("Creating notification table...")
                db.create_all()
                print("Notification table created.")

            print("Database schema update completed successfully!")
            return True

        except Exception as e:
            print(f"Error updating database: {str(e)}")
            db.session.rollback()
            return False

if __name__ == '__main__':
    success = update_database()
    if success:
        print("\n✅ Database update completed successfully!")
        print("You can now run the application with: python app.py")
    else:
        print("\n❌ Database update failed. Please check the errors above.")
