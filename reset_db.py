from app import app, db, populate_database
from sqlalchemy import text

def reset_database():
    """Completely reset the database by dropping all tables and recreating them"""
    with app.app_context():
        print("Dropping all existing tables...")
        
        # Drop all tables
        db.drop_all()
        print("All tables dropped successfully!")
        
        print("Creating new tables with updated schema...")
        db.create_all()
        print("New tables created successfully!")
        
        print("Populating database with fresh sample data...")
        populate_database()
        
        print("Database reset and populated successfully!")
        print("\nSample data includes:")
        print("- 5 schools")
        print("- 25 teachers (5 per school) with passwords")
        print("- 10 pediatricians with passwords and ratings")
        print("- 10 parents with children")
        print("- 15 children randomly assigned to teachers and doctors")
        print("\nSample login credentials:")
        print("Parents: john_smith | parent123")
        print("Teachers: sarah.johnson@lincoln.edu | teacher123")
        print("Doctors: sarah.williams@pediatrics.com | doctor123")
        print("\nYou can now run the application with: python app.py")

if __name__ == '__main__':
    reset_database() 