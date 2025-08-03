from app import app, db, School, Teacher, Doctor, Parent, Student, HealthRecord, EmergencyContact, Vaccination, Message
from werkzeug.security import generate_password_hash
from datetime import datetime, date, timedelta
import random

def populate_database():
    """Populate the database with sample data"""
    
    # Clear existing data
    db.drop_all()
    db.create_all()
    
    print("Creating schools...")
    schools = []
    school_names = [
        "Sunshine Elementary School",
        "Maplewood Middle School", 
        "Riverside High School",
        "Oakridge Academy",
        "Pine Valley School"
    ]
    
    for i, name in enumerate(school_names, 1):
        school = School(
            id=i,
            name=name,
            address=f"Address {i}, City, State {i}2345"
        )
        schools.append(school)
        db.session.add(school)
    
    print("Creating teachers...")
    teachers = []
    teacher_names = [
        "Sarah Johnson", "Michael Chen", "Emily Rodriguez", "David Thompson", "Lisa Wang",
        "James Wilson", "Maria Garcia", "Robert Brown", "Jennifer Lee", "Christopher Davis",
        "Amanda Martinez", "Daniel Anderson", "Jessica Taylor", "Matthew White", "Ashley Clark",
        "Ryan Lewis", "Nicole Hall", "Kevin Young", "Stephanie King", "Andrew Wright",
        "Rachel Green", "Jonathan Baker", "Melissa Adams", "Steven Nelson", "Lauren Carter"
    ]
    
    subjects = ["Math", "Science", "English", "History", "Art"]
    
    for i, name in enumerate(teacher_names, 1):
        school_id = ((i - 1) // 5) + 1
        teacher = Teacher(
            id=i,
            name=name,
            email=f"{name.lower().replace(' ', '.')}@school{i}.edu",
            subject=subjects[(i - 1) % 5],
            school_id=school_id,
            password_hash=generate_password_hash("password123")
        )
        teachers.append(teacher)
        db.session.add(teacher)
    
    print("Creating doctors...")
    doctors = []
    doctor_names = [
        "Dr. Sarah Williams", "Dr. Michael Johnson", "Dr. Emily Davis", "Dr. David Brown", "Dr. Lisa Miller",
        "Dr. James Wilson", "Dr. Maria Garcia", "Dr. Robert Anderson", "Dr. Jennifer Taylor", "Dr. Christopher Moore"
    ]
    
    specializations = ["Pediatrics", "Child Psychology", "Pediatric Cardiology", "Pediatric Neurology", "Pediatric Surgery"]
    
    for i, name in enumerate(doctor_names, 1):
        doctor = Doctor(
            id=i,
            name=name,
            email=f"{name.lower().replace(' ', '.').replace('dr.', '')}@hospital.com",
            specialization=specializations[(i - 1) % 5],
            rating=round(random.uniform(4.0, 5.0), 1),
            password_hash=generate_password_hash("password123")
        )
        doctors.append(doctor)
        db.session.add(doctor)
    
    print("Creating parents...")
    parents = []
    parent_usernames = [
        "john_smith", "mary_jones", "robert_wilson", "lisa_davis", "michael_brown",
        "sarah_miller", "david_garcia", "jennifer_rodriguez", "christopher_martinez", "amanda_anderson"
    ]
    
    for i, username in enumerate(parent_usernames, 1):
        parent = Parent(
            id=i,
            username=username,
            email=f"{username}@email.com",
            password_hash=generate_password_hash("password123"),
            phone=f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        )
        parents.append(parent)
        db.session.add(parent)
    
    print("Creating students...")
    students = []
    student_names = [
        "Emma Smith", "Liam Johnson", "Olivia Williams", "Noah Brown", "Ava Jones",
        "Ethan Garcia", "Isabella Miller", "Mason Davis", "Sophia Rodriguez", "Lucas Wilson",
        "Mia Anderson", "Oliver Taylor", "Charlotte Thomas", "Elijah Jackson", "Amelia White",
        "James Harris", "Harper Martin", "Benjamin Thompson", "Evelyn Garcia", "Sebastian Martinez",
        "Abigail Robinson", "Jack Clark", "Emily Rodriguez", "Owen Lewis", "Elizabeth Lee"
    ]
    
    for i, name in enumerate(student_names, 1):
        student = Student(
            id=i,
            name=name,
            age=random.randint(5, 17),
            parent_id=((i - 1) % 10) + 1,
            teacher_id=((i - 1) % 25) + 1,
            doctor_id=((i - 1) % 10) + 1
        )
        students.append(student)
        db.session.add(student)
    
    print("Creating health records...")
    # Create sample health records with height and weight data for growth charts
    for student in students:
        # Create 3-5 health records per student over the past year
        num_records = random.randint(3, 5)
        base_date = datetime.now() - timedelta(days=365)
        
        for j in range(num_records):
            record_date = base_date + timedelta(days=j * (365 // num_records))
            
            # Generate realistic height and weight based on age
            age = student.age
            if age < 10:
                height = random.uniform(100, 140)  # cm
                weight = random.uniform(15, 35)    # kg
            elif age < 15:
                height = random.uniform(130, 170)  # cm
                weight = random.uniform(25, 60)    # kg
            else:
                height = random.uniform(150, 180)  # cm
                weight = random.uniform(40, 80)    # kg
            
            # Add some variation to show growth
            height += j * random.uniform(1, 3)
            weight += j * random.uniform(0.5, 2)
            
            health_record = HealthRecord(
                student_id=student.id,
                record_date=record_date,
                record_type='manual',
                height=round(height, 1),
                weight=round(weight, 1),
                blood_pressure=f"{random.randint(90, 130)}/{random.randint(60, 85)}",
                heart_rate=random.randint(60, 100),
                temperature=round(random.uniform(36.5, 37.5), 1),
                allergies=random.choice(["None", "Peanuts", "Dairy", "Dust", "Pollen", "None"]),
                medications=random.choice(["None", "Inhaler", "Vitamins", "None"]),
                symptoms=random.choice(["None", "Cough", "Fever", "Headache", "None"]),
                diagnosis=random.choice(["Healthy", "Common cold", "Allergies", "Healthy"]),
                treatment_plan=random.choice(["None", "Rest and fluids", "Antihistamines", "None"]),
                notes=f"Regular checkup for {student.name}",
                created_by='parent',
                created_by_id=student.parent_id
            )
            db.session.add(health_record)
    
    print("Creating emergency contacts...")
    # Create emergency contacts for each student
    for student in students:
        # Create 2-4 emergency contacts per student
        num_contacts = random.randint(2, 4)
        
        for j in range(num_contacts):
            contact_names = [
                f"Grandma {student.name.split()[0]}",
                f"Grandpa {student.name.split()[0]}",
                f"Aunt {student.name.split()[0]}",
                f"Uncle {student.name.split()[0]}",
                f"Family Friend {student.name.split()[0]}"
            ]
            
            contact = EmergencyContact(
                student_id=student.id,
                name=contact_names[j],
                relationship=random.choice(["Grandmother", "Grandfather", "Aunt", "Uncle", "Family Friend"]),
                phone=f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
                email=f"emergency{j}@email.com",
                is_primary=(j == 0),  # First contact is primary
                can_pickup=random.choice([True, True, True, False]),  # Most can pickup
                medical_authority=random.choice([True, False, False])  # Some have medical authority
            )
            db.session.add(contact)
    
    print("Creating vaccination records...")
    # Common vaccines for children
    vaccines = [
        ("DTaP", "Diphtheria, Tetanus, Pertussis"),
        ("MMR", "Measles, Mumps, Rubella"),
        ("Varicella", "Chickenpox"),
        ("Hepatitis B", "Hepatitis B"),
        ("Hepatitis A", "Hepatitis A"),
        ("IPV", "Polio"),
        ("Hib", "Haemophilus influenzae type b"),
        ("PCV13", "Pneumococcal"),
        ("Rotavirus", "Rotavirus"),
        ("Influenza", "Annual Flu Shot")
    ]
    
    for student in students:
        # Create vaccination records for each student
        num_vaccines = random.randint(5, 8)
        selected_vaccines = random.sample(vaccines, num_vaccines)
        
        for vaccine_name, vaccine_desc in selected_vaccines:
            # Generate realistic vaccination dates
            if "Annual" in vaccine_desc:
                # Annual vaccines - multiple doses
                for year in range(student.age - 2, student.age + 1):
                    if year > 0:
                        vaccination = Vaccination(
                            student_id=student.id,
                            vaccine_name=vaccine_name,
                            date_given=date(year, random.randint(1, 12), random.randint(1, 28)),
                            next_due_date=date(year + 1, random.randint(1, 12), random.randint(1, 28)),
                            batch_number=f"B{random.randint(1000, 9999)}",
                            administered_by=random.choice(["Dr. Smith", "Dr. Johnson", "Nurse Williams"]),
                            notes=f"Annual {vaccine_name} vaccination"
                        )
                        db.session.add(vaccination)
            else:
                # Regular vaccines
                vaccination = Vaccination(
                    student_id=student.id,
                    vaccine_name=vaccine_name,
                    date_given=date(student.age - 1, random.randint(1, 12), random.randint(1, 28)),
                    next_due_date=None,  # Most childhood vaccines don't need boosters
                    batch_number=f"B{random.randint(1000, 9999)}",
                    administered_by=random.choice(["Dr. Smith", "Dr. Johnson", "Nurse Williams"]),
                    notes=f"Standard {vaccine_name} vaccination"
                )
                db.session.add(vaccination)
    
    print("Creating sample messages...")
    # Create some sample messages between users
    message_subjects = [
        "Health Update",
        "Medication Question",
        "Appointment Reminder",
        "Emergency Contact Update",
        "Growth Concerns",
        "Vaccination Schedule",
        "Allergy Alert",
        "Behavioral Notes",
        "Academic Progress",
        "Medical Records Request"
    ]
    
    message_contents = [
        "I wanted to update you on the recent health checkup.",
        "Do you have any questions about the prescribed medication?",
        "This is a reminder about the upcoming appointment.",
        "Please update the emergency contact information.",
        "I've noticed some concerns about growth patterns.",
        "Let's discuss the vaccination schedule.",
        "Important allergy information to share.",
        "Some behavioral observations to discuss.",
        "Academic progress update for your review.",
        "Requesting access to recent medical records."
    ]
    
    # Create messages between parents, teachers, and doctors
    for i in range(20):  # Create 20 sample messages
        sender_type = random.choice(['parent', 'teacher', 'doctor'])
        recipient_type = random.choice(['parent', 'teacher', 'doctor'])
        
        # Ensure sender and recipient are different
        if sender_type == recipient_type:
            continue
            
        # Get a random student for context
        student = random.choice(students)
        
        # Determine sender and recipient IDs based on student relationships
        if sender_type == 'parent':
            sender_id = student.parent_id
        elif sender_type == 'teacher':
            sender_id = student.teacher_id
        else:  # doctor
            sender_id = student.doctor_id
            
        if recipient_type == 'parent':
            recipient_id = student.parent_id
        elif recipient_type == 'teacher':
            recipient_id = student.teacher_id
        else:  # doctor
            recipient_id = student.doctor_id
        
        message = Message(
            sender_type=sender_type,
            sender_id=sender_id,
            recipient_type=recipient_type,
            recipient_id=recipient_id,
            subject=random.choice(message_subjects),
            message=random.choice(message_contents),
            sent_date=datetime.now() - timedelta(days=random.randint(1, 30)),
            is_read=random.choice([True, False]),
            student_id=student.id
        )
        db.session.add(message)
    
    # Commit all changes
    db.session.commit()
    
    print("Database populated successfully!")
    print(f"Created {len(schools)} schools")
    print(f"Created {len(teachers)} teachers")
    print(f"Created {len(doctors)} doctors")
    print(f"Created {len(parents)} parents")
    print(f"Created {len(students)} students")
    print("Created health records with growth data")
    print("Created emergency contacts")
    print("Created vaccination records")
    print("Created sample messages")

if __name__ == "__main__":
    with app.app_context():
        populate_database() 