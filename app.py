from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort, Response, current_app
import time
from sqlalchemy import select
from flask_mail import Mail, Message
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from datetime import date
import os
import json
import re
from datetime import datetime, date
from fhir.resources.patient import Patient
from fhir.resources.observation import Observation
from fhir.resources.humanname import HumanName
from fhir.resources.codeableconcept import CodeableConcept
from fhir.resources.coding import Coding
from fhir.resources.quantity import Quantity
from twilio.rest import Client

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
# Twilio Config
app.config['TWILIO_ACCOUNT_SID'] = 'your-account-sid'
app.config['TWILIO_AUTH_TOKEN'] = 'your-auth-token'
app.config['TWILIO_PHONE_NUMBER'] = '+1234567890'  # Your Twilio phone number

# Email Config
app.config['MAIL_SERVER'] = 'smtp.example.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your-email@example.com'
app.config['MAIL_PASSWORD'] = 'your-email-password'
app.config['MAIL_DEFAULT_SENDER'] = 'noreply@example.com'

# Initialize Flask-Mail
mail = Mail(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://neondb_owner:npg_X3cU1FHVgwYx@ep-billowing-heart-afnvsul2-pooler.c-2.us-west-2.aws.neon.tech/neondb?sslmode=prefer'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

ALLOWED_EXTENSIONS = {'pdf', 'txt', 'doc', 'docx'}

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class School(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    teachers = db.relationship('Teacher', backref='school', lazy=True)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(50), nullable=False)
    school_id = db.Column(db.Integer, db.ForeignKey('school.id'), nullable=False)
    students = db.relationship('Student', backref='teacher', lazy=True)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, default=0.0)
    experience_years = db.Column(db.Integer, default=0)
    patients = db.relationship('Student', backref='doctor', lazy=True)

class Parent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))  # Optional phone number for SMS notifications
    children = db.relationship('Student', backref='parent', lazy=True)

# Unified User class for Flask-Login
class User(UserMixin):
    def __init__(self, user_obj, user_type):
        self.user_obj = user_obj
        self.user_type = user_type
        self.id = user_obj.id
    
    def get_id(self):
        return f"{self.user_type}_{self.user_obj.id}"
    
    @staticmethod
    def get_user_type_from_id(user_id):
        if user_id.startswith('parent_'):
            return 'parent'
        elif user_id.startswith('teacher_'):
            return 'teacher'
        elif user_id.startswith('doctor_'):
            return 'doctor'
        return None

class Student(db.Model):
    def fhir_patient(self):
        """Convert Student to FHIR Patient resource"""
        patient = Patient.construct()
        patient.id = str(self.id)
        patient.active = True
        
        # Add name
        name = HumanName.construct()
        name.use = "official"
        name.family = self.name.split()[-1] if ' ' in self.name else self.name
        name.given = [self.name.split()[0]] if ' ' in self.name else []
        patient.name = [name]
        
        # Add birth date (approximate from age)
        birth_year = date.today().year - self.age
        patient.birthDate = date(birth_year, 1, 1).isoformat()
        
        # Add gender (default to unknown since we don't track it)
        patient.gender = "unknown"
        
        return patient
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('parent.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    health_records = db.relationship('HealthRecord', backref='student', lazy=True, cascade='all, delete-orphan')
    emergency_contacts = db.relationship('EmergencyContact', backref='student', lazy=True, cascade='all, delete-orphan')
    vaccinations = db.relationship('Vaccination', backref='student', lazy=True, cascade='all, delete-orphan')
    messages = db.relationship('Message', backref='student', lazy=True, cascade='all, delete-orphan')

class HealthRecord(db.Model):
    def fhir_observation(self):
        """Convert HealthRecord to FHIR Observation resource"""
        observation = Observation.construct()
        observation.id = str(self.id)
        observation.status = "final"
        observation.effectiveDateTime = self.record_date.isoformat()
        
        # Link to patient
        observation.subject = {
            "reference": f"Patient/{self.student_id}",
            "type": "Patient"
        }
        
        # Add category
        observation.category = [CodeableConcept.construct()]
        observation.category[0].coding = [Coding.construct()]
        observation.category[0].coding[0].system = "http://terminology.hl7.org/CodeSystem/observation-category"
        observation.category[0].coding[0].code = "vital-signs"
        observation.category[0].coding[0].display = "Vital Signs"
        
        # Add components for each measurement
        components = []
        
        if self.height:
            height_comp = self._create_quantity_component(
                "height",
                self.height,
                "cm",
                "http://unitsofmeasure.org",
                "Body height",
                "8302-2"
            )
            components.append(height_comp)
            
        if self.weight:
            weight_comp = self._create_quantity_component(
                "weight",
                self.weight,
                "kg",
                "http://unitsofmeasure.org",
                "Body weight",
                "29463-7"
            )
            components.append(weight_comp)
            
        if self.blood_pressure:
            bp_parts = self.blood_pressure.split('/')
            if len(bp_parts) == 2:
                systolic = self._create_quantity_component(
                    "systolic",
                    float(bp_parts[0]),
                    "mm[Hg]",
                    "http://unitsofmeasure.org",
                    "Systolic blood pressure",
                    "8480-6"
                )
                diastolic = self._create_quantity_component(
                    "diastolic",
                    float(bp_parts[1]),
                    "mm[Hg]",
                    "http://unitsofmeasure.org",
                    "Diastolic blood pressure",
                    "8462-4"
                )
                components.extend([systolic, diastolic])
                
        if self.heart_rate:
            hr_comp = self._create_quantity_component(
                "heart-rate",
                self.heart_rate,
                "/min",
                "http://unitsofmeasure.org",
                "Heart rate",
                "8867-4"
            )
            components.append(hr_comp)
            
        if self.temperature:
            temp_comp = self._create_quantity_component(
                "temperature",
                self.temperature,
                "Cel",
                "http://unitsofmeasure.org",
                "Body temperature",
                "8310-5"
            )
            components.append(temp_comp)
            
        observation.component = components
        return observation
        
    def _create_quantity_component(self, code, value, unit, system, display, loinc_code):
        """Helper to create observation component with quantity value"""
        comp = Observation.Component.construct()
        comp.code = CodeableConcept.construct()
        comp.code.coding = [Coding.construct()]
        comp.code.coding[0].system = "http://loinc.org"
        comp.code.coding[0].code = loinc_code
        comp.code.coding[0].display = display
        comp.valueQuantity = Quantity.construct()
        comp.valueQuantity.value = value
        comp.valueQuantity.unit = unit
        comp.valueQuantity.system = system
        comp.valueQuantity.code = unit
        return comp
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    record_date = db.Column(db.DateTime, default=datetime.utcnow)
    record_type = db.Column(db.String(50), nullable=False)  # 'manual', 'upload', 'analysis'
    height = db.Column(db.Float)  # in cm
    weight = db.Column(db.Float)  # in kg
    blood_pressure = db.Column(db.String(20))  # e.g., "120/80"
    heart_rate = db.Column(db.Integer)  # bpm
    temperature = db.Column(db.Float)  # in Celsius
    allergies = db.Column(db.Text)
    medications = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    treatment_plan = db.Column(db.Text)
    notes = db.Column(db.Text)
    file_path = db.Column(db.String(255))  # for uploaded files
    analyzed_data = db.Column(db.JSON)  # for extracted data from reports
    created_by = db.Column(db.String(50))  # 'parent', 'teacher', 'doctor'
    created_by_id = db.Column(db.Integer)  # ID of the user who created the record

class EmergencyContact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    relationship = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    is_primary = db.Column(db.Boolean, default=False)
    can_pickup = db.Column(db.Boolean, default=True)
    medical_authority = db.Column(db.Boolean, default=False)

class Vaccination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    vaccine_name = db.Column(db.String(100), nullable=False)
    date_given = db.Column(db.Date, nullable=False)
    next_due_date = db.Column(db.Date)
    batch_number = db.Column(db.String(50))
    administered_by = db.Column(db.String(100))
    notes = db.Column(db.Text)
    is_completed = db.Column(db.Boolean, default=True)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_type = db.Column(db.String(20), nullable=False)  # 'parent', 'teacher', 'doctor'
    sender_id = db.Column(db.Integer, nullable=False)
    recipient_type = db.Column(db.String(20), nullable=False)
    recipient_id = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    sent_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))

class NotificationService:
    """Service for sending various notifications"""
    
    @staticmethod
    def send_email(to, subject, template, **kwargs):
        """Send email using specified template"""
        try:
            msg = Message(
                subject,
                recipients=[to],
                html=render_template(f'emails/{template}', **kwargs)
            )
            mail.send(msg)
            return True
        except Exception as e:
            current_app.logger.error(f"Failed to send email: {str(e)}")
            return False

    @staticmethod
    def send_vaccination_email(student, vaccination):
        """Send email notification about vaccination"""
        return NotificationService.send_email(
            to=student.parent.email,
            subject=f"Vaccination Notification for {student.name}",
            template='vaccination.html',
            student=student,
            vaccination=vaccination
        )

    @staticmethod
    def send_emergency_contact_email(student, contact):
        """Send email notification about emergency contact"""
        return NotificationService.send_email(
            to=student.parent.email,
            subject=f"Emergency Contact Update for {student.name}",
            template='emergency_contact.html',
            student=student,
            contact=contact
        )

    @staticmethod
    def send_in_app_notification(user_type, user_id, title, message, notification_type='info'):
        """Send in-app notification to specific user"""
        try:
            create_notification(
                user_type=user_type,
                user_id=user_id,
                title=title,
                message=message,
                notification_type=notification_type
            )
            return True
        except Exception as e:
            current_app.logger.error(f"Failed to create in-app notification: {str(e)}")
            return False

# Remove duplicate NotificationService class - functionality moved to the first one
    
    @staticmethod
    def send_vaccination_reminder(student, vaccination=None):
        """Send SMS and in-app reminder for upcoming vaccination"""
        try:
            # Check if Twilio credentials are configured
            if (app.config.get('TWILIO_ACCOUNT_SID') and
                app.config.get('TWILIO_AUTH_TOKEN') and
                app.config['TWILIO_ACCOUNT_SID'] != 'your-account-sid'):

                client = Client(app.config['TWILIO_ACCOUNT_SID'], app.config['TWILIO_AUTH_TOKEN'])

                if vaccination:
                    sms_message = f"Reminder: {student.name} has {vaccination.vaccine_name} due on {vaccination.next_due_date.strftime('%Y-%m-%d')}"
                    in_app_title = "Vaccination Reminder"
                    in_app_message = f"{student.name}'s {vaccination.vaccine_name} is due on {vaccination.next_due_date.strftime('%m/%d/%Y')}"
                else:
                    sms_message = f"Reminder: {student.name} has vaccinations due soon"
                    in_app_title = "Vaccination Reminder"
                    in_app_message = f"{student.name} has vaccinations coming due soon"

                # Send SMS only if parent has phone number and phone field exists
                parent_phone = getattr(student.parent, 'phone', None)
                if parent_phone:
                    client.messages.create(
                        body=sms_message,
                        from_=app.config['TWILIO_PHONE_NUMBER'],
                        to=parent_phone
                    )
            else:
                # Twilio not configured, just show in-app notification
                if vaccination:
                    in_app_title = "Vaccination Reminder"
                    in_app_message = f"{student.name}'s {vaccination.vaccine_name} is due on {vaccination.next_due_date.strftime('%m/%d/%Y')}"
                else:
                    in_app_title = "Vaccination Reminder"
                    in_app_message = f"{student.name} has vaccinations coming due soon"

            # Send in-app notification (this should always work)
            NotificationService.send_in_app_notification(
                user_type='parent',
                user_id=student.parent_id,
                title=in_app_title,
                message=in_app_message,
                notification_type='warning'
            )

            return True
        except Exception as e:
            current_app.logger.error(f"Failed to send notification: {str(e)}")
            return False

    @staticmethod
    def send_emergency_alert(student, message):
        """Send emergency contact alert to all authorized contacts via SMS and in-app"""
        try:
            contacts = EmergencyContact.query.filter_by(
                student_id=student.id,
                medical_authority=True
            ).all()

            # Check if Twilio is configured
            twilio_configured = (app.config.get('TWILIO_ACCOUNT_SID') and
                               app.config.get('TWILIO_AUTH_TOKEN') and
                               app.config['TWILIO_ACCOUNT_SID'] != 'your-account-sid')

            if twilio_configured:
                client = Client(app.config['TWILIO_ACCOUNT_SID'], app.config['TWILIO_AUTH_TOKEN'])

            for contact in contacts:
                try:
                    # Send SMS only if Twilio is configured
                    if twilio_configured and contact.phone:
                        client.messages.create(
                            body=f"ALERT: {message}",
                            from_=app.config['TWILIO_PHONE_NUMBER'],
                            to=contact.phone
                        )

                    # Send in-app notification if contact is a registered user
                    if contact.email:
                        user = Parent.query.filter_by(email=contact.email).first()
                        if user:
                            NotificationService.send_in_app_notification(
                                user_type='parent',
                                user_id=user.id,
                                title="Emergency Alert",
                                message=f"ALERT for {student.name}: {message}",
                                notification_type='danger'
                            )

                except Exception as e:
                    current_app.logger.error(f"Failed to send emergency alert to {contact.name}: {str(e)}")

        except Exception as e:
            current_app.logger.error(f"Failed to send emergency alerts: {str(e)}")

@login_manager.user_loader
def load_user(user_id):
    user_type = User.get_user_type_from_id(user_id)
    if not user_type:
        return None
    
    user_id_num = int(user_id.split('_')[1])
    
    if user_type == 'parent':
        user_obj = Parent.query.get(user_id_num)
    elif user_type == 'teacher':
        user_obj = Teacher.query.get(user_id_num)
    elif user_type == 'doctor':
        user_obj = Doctor.query.get(user_id_num)
    else:
        return None
    
    if user_obj:
        return User(user_obj, user_type)
    
    return None

@app.context_processor
def inject_user_type():
    def get_user_type():
        if current_user.is_authenticated:
            return current_user.user_type
        return None
    return dict(get_user_type=get_user_type)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user_type = request.form['user_type']
        
        print(f"Login attempt - Type: {user_type}, Username: {username}")
        
        user = None
        if user_type == 'parent':
            user = Parent.query.filter_by(username=username).first()
        elif user_type == 'teacher':
            user = Teacher.query.filter_by(email=username).first()
        elif user_type == 'doctor':
            user = Doctor.query.filter_by(email=username).first()
        
        if user:
            print(f"User found: {type(user)}")
            if check_password_hash(user.password_hash, password):
                print("Password correct, logging in...")
                # Create unified user object
                unified_user = User(user, user_type)
                login_user(unified_user)
                if user_type == 'parent':
                    return redirect(url_for('dashboard'))
                elif user_type == 'teacher':
                    return redirect(url_for('teacher_dashboard'))
                elif user_type == 'doctor':
                    return redirect(url_for('doctor_dashboard'))
            else:
                print("Password incorrect")
                flash('Invalid password')
        else:
            print("User not found")
            flash('User not found')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        child_name = request.form['child_name']
        child_age = request.form['child_age']
        teacher_id = request.form['teacher_id']
        doctor_id = request.form['doctor_id']
        
        # Check if user already exists
        if Parent.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html', teachers=Teacher.query.all(), doctors=Doctor.query.all())
        
        if Parent.query.filter_by(email=email).first():
            flash('Email already exists')
            return render_template('register.html', teachers=Teacher.query.all(), doctors=Doctor.query.all())
        
        # Create parent
        parent = Parent(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(parent)
        db.session.flush()  # Get the parent ID
        
        # Create student
        student = Student(
            name=child_name,
            age=child_age,
            parent_id=parent.id,
            teacher_id=teacher_id,
            doctor_id=doctor_id
        )
        db.session.add(student)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html', teachers=Teacher.query.all(), doctors=Doctor.query.all())

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.user_type != 'parent':
        flash('Access denied. Parent account required.')
        return redirect(url_for('login'))
    children = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
    return render_template('dashboard.html', children=children)

@app.route('/teacher-dashboard')
@login_required
def teacher_dashboard():
    print(f"Teacher dashboard accessed by: {current_user.user_type}")
    if current_user.user_type != 'teacher':
        print(f"Access denied - user is {current_user.user_type}")
        flash('Access denied. Teacher account required.')
        return redirect(url_for('login'))
    students = Student.query.filter_by(teacher_id=current_user.user_obj.id).all()
    return render_template('teacher_dashboard.html', students=students, teacher=current_user.user_obj)

@app.route('/doctor-dashboard')
@login_required
def doctor_dashboard():
    print(f"Doctor dashboard accessed by: {current_user.user_type}")
    if current_user.user_type != 'doctor':
        print(f"Access denied - user is {current_user.user_type}")
        flash('Access denied. Doctor account required.')
        return redirect(url_for('login'))
    patients = Student.query.filter_by(doctor_id=current_user.user_obj.id).all()
    return render_template('doctor_dashboard.html', patients=patients, doctor=current_user.user_obj)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def analyze_health_report(file_path):
    """Analyze uploaded health report and extract relevant data"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read().lower()
        
        analyzed_data = {}
        
        # Extract height (look for cm or inches)
        height_match = re.search(r'height[:\s]*(\d+(?:\.\d+)?)\s*(cm|inches?)', content)
        if height_match:
            height = float(height_match.group(1))
            if height_match.group(2) in ['inches', 'inch']:
                height *= 2.54  # Convert to cm
            analyzed_data['height'] = height
        
        # Extract weight (look for kg or lbs)
        weight_match = re.search(r'weight[:\s]*(\d+(?:\.\d+)?)\s*(kg|lbs?|pounds?)', content)
        if weight_match:
            weight = float(weight_match.group(1))
            if weight_match.group(2) in ['lbs', 'lb', 'pounds']:
                weight *= 0.453592  # Convert to kg
            analyzed_data['weight'] = weight
        
        # Extract blood pressure
        bp_match = re.search(r'blood\s*pressure[:\s]*(\d+/\d+)', content)
        if bp_match:
            analyzed_data['blood_pressure'] = bp_match.group(1)
        
        # Extract heart rate
        hr_match = re.search(r'heart\s*rate[:\s]*(\d+)\s*bpm', content)
        if hr_match:
            analyzed_data['heart_rate'] = int(hr_match.group(1))
        
        # Extract temperature
        temp_match = re.search(r'temperature[:\s]*(\d+(?:\.\d+)?)\s*(c|f)', content)
        if temp_match:
            temp = float(temp_match.group(1))
            if temp_match.group(2) == 'f':
                temp = (temp - 32) * 5/9  # Convert to Celsius
            analyzed_data['temperature'] = temp
        
        # Extract allergies
        allergy_match = re.search(r'allergies?[:\s]*(.*?)(?:\n|\.|$)', content)
        if allergy_match:
            analyzed_data['allergies'] = allergy_match.group(1).strip()
        
        # Extract medications
        med_match = re.search(r'medications?[:\s]*(.*?)(?:\n|\.|$)', content)
        if med_match:
            analyzed_data['medications'] = med_match.group(1).strip()
        
        # Extract symptoms
        symptom_match = re.search(r'symptoms?[:\s]*(.*?)(?:\n|\.|$)', content)
        if symptom_match:
            analyzed_data['symptoms'] = symptom_match.group(1).strip()
        
        # Extract diagnosis
        diagnosis_match = re.search(r'diagnosis[:\s]*(.*?)(?:\n|\.|$)', content)
        if diagnosis_match:
            analyzed_data['diagnosis'] = diagnosis_match.group(1).strip()
        
        return analyzed_data
    except Exception as e:
        print(f"Error analyzing file: {e}")
        return {}

@app.route('/health-records/<int:student_id>')
@login_required
def health_records(student_id):
    """View health records for a specific student"""
    student = Student.query.get_or_404(student_id)
    
    # Check if user has access to this student
    if current_user.user_type == 'parent':
        if student.parent_id != current_user.user_obj.id:
            flash('Access denied.')
            return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher':
        if student.teacher_id != current_user.user_obj.id:
            flash('Access denied.')
            return redirect(url_for('teacher_dashboard'))
    elif current_user.user_type == 'doctor':
        if student.doctor_id != current_user.user_obj.id:
            flash('Access denied.')
            return redirect(url_for('doctor_dashboard'))
    
    records = HealthRecord.query.filter_by(student_id=student_id).order_by(HealthRecord.record_date.desc()).all()
    return render_template('health_records.html', student=student, records=records)

@app.route('/add-health-record/<int:student_id>', methods=['GET', 'POST'])
@login_required
def add_health_record(student_id):
    """Add a new health record manually"""
    student = Student.query.get_or_404(student_id)
    
    # Check access permissions
    if current_user.user_type not in ['parent', 'teacher']:
        flash('Only parents and teachers can add health records.')
        return redirect(url_for('health_records', student_id=student_id))
    
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher' and student.teacher_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('teacher_dashboard'))
    
    if request.method == 'POST':
        record = HealthRecord(
            student_id=student_id,
            record_type='manual',
            height=request.form.get('height'),
            weight=request.form.get('weight'),
            blood_pressure=request.form.get('blood_pressure'),
            heart_rate=request.form.get('heart_rate'),
            temperature=request.form.get('temperature'),
            allergies=request.form.get('allergies'),
            medications=request.form.get('medications'),
            symptoms=request.form.get('symptoms'),
            diagnosis=request.form.get('diagnosis'),
            treatment_plan=request.form.get('treatment_plan'),
            notes=request.form.get('notes'),
            created_by=current_user.user_type,
            created_by_id=current_user.user_obj.id
        )
        
        db.session.add(record)
        db.session.commit()
        flash('Health record added successfully!')
        return redirect(url_for('health_records', student_id=student_id))
    
    return render_template('add_health_record.html', student=student)

@app.route('/upload-health-report/<int:student_id>', methods=['GET', 'POST'])
@login_required
def upload_health_report(student_id):
    """Upload and analyze a health report file"""
    student = Student.query.get_or_404(student_id)
    
    # Check access permissions
    if current_user.user_type not in ['parent', 'teacher']:
        flash('Only parents and teachers can upload health reports.')
        return redirect(url_for('health_records', student_id=student_id))
    
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher' and student.teacher_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('teacher_dashboard'))
    
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{student_id}_{filename}")
            file.save(file_path)
            
            # Analyze the uploaded file
            analyzed_data = analyze_health_report(file_path)
            
            # Create health record with analyzed data
            record = HealthRecord(
                student_id=student_id,
                record_type='upload',
                file_path=file_path,
                analyzed_data=analyzed_data,
                height=analyzed_data.get('height'),
                weight=analyzed_data.get('weight'),
                blood_pressure=analyzed_data.get('blood_pressure'),
                heart_rate=analyzed_data.get('heart_rate'),
                temperature=analyzed_data.get('temperature'),
                allergies=analyzed_data.get('allergies'),
                medications=analyzed_data.get('medications'),
                symptoms=analyzed_data.get('symptoms'),
                diagnosis=analyzed_data.get('diagnosis'),
                notes=f"Uploaded file: {filename}. Analyzed data extracted automatically.",
                created_by=current_user.user_type,
                created_by_id=current_user.user_obj.id
            )
            
            db.session.add(record)
            db.session.commit()
            
            flash(f'Health report uploaded and analyzed successfully! Extracted {len(analyzed_data)} data points.')
            return redirect(url_for('health_records', student_id=student_id))
        else:
            flash('Invalid file type. Allowed: pdf, txt, doc, docx')
    
    return render_template('upload_health_report.html', student=student)

@app.route('/growth-chart/<int:student_id>')
@login_required
def growth_chart(student_id):
    """View growth chart for a student"""
    student = Student.query.get_or_404(student_id)
    
    # Check access permissions
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher' and student.teacher_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('teacher_dashboard'))
    elif current_user.user_type == 'doctor' and student.doctor_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('doctor_dashboard'))
    
    # Get growth records (height and weight)
    growth_records = HealthRecord.query.filter_by(student_id=student_id).filter(
        (HealthRecord.height.isnot(None)) | (HealthRecord.weight.isnot(None))
    ).order_by(HealthRecord.record_date).all()
    
    # Prepare data for charts
    chart_data = {
        'dates': [],
        'heights': [],
        'weights': [],
        'bmi': []
    }
    
    for record in growth_records:
        if record.height and record.weight:
            chart_data['dates'].append(record.record_date.strftime('%Y-%m-%d'))
            chart_data['heights'].append(record.height)
            chart_data['weights'].append(record.weight)
            # Calculate BMI: weight(kg) / (height(m))^2
            height_m = record.height / 100
            bmi = record.weight / (height_m * height_m)
            chart_data['bmi'].append(round(bmi, 1))
    
    return render_template('growth_chart.html', student=student, chart_data=chart_data)

@app.route('/emergency-contacts/<int:student_id>')
@login_required
def emergency_contacts(student_id):
    """View and manage emergency contacts"""
    student = Student.query.get_or_404(student_id)
    
    # Check access permissions
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher' and student.teacher_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('teacher_dashboard'))
    elif current_user.user_type == 'doctor' and student.doctor_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('doctor_dashboard'))
    
    contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
    return render_template('emergency_contacts.html', student=student, contacts=contacts)

@app.route('/add-emergency-contact/<int:student_id>', methods=['GET', 'POST'])
@login_required
def add_emergency_contact(student_id):
    """Add a new emergency contact"""
    student = Student.query.get_or_404(student_id)
    
    # Only parents can add emergency contacts
    if current_user.user_type != 'parent' or student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        contact = EmergencyContact(
            student_id=student_id,
            name=request.form['name'],
            relationship=request.form['relationship'],
            phone=request.form['phone'],
            email=request.form.get('email'),
            is_primary=bool(request.form.get('is_primary')),
            can_pickup=bool(request.form.get('can_pickup')),
            medical_authority=bool(request.form.get('medical_authority'))
        )
        
        db.session.add(contact)
        db.session.commit()
        flash('Emergency contact added successfully!')
        
        # Send alert if this is a primary contact
        if contact.is_primary:
            message = f"New primary emergency contact added for {student.name}: {contact.name} ({contact.relationship})"
            NotificationService.send_emergency_alert(student, message)
            
        return redirect(url_for('emergency_contacts', student_id=student_id))
    
    return render_template('add_emergency_contact.html', student=student)

@app.route('/vaccinations/<int:student_id>')
@login_required
def vaccinations(student_id):
    """View vaccination records"""
    student = Student.query.get_or_404(student_id)
    
    # Check access permissions
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'teacher' and student.teacher_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('teacher_dashboard'))
    elif current_user.user_type == 'doctor' and student.doctor_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('doctor_dashboard'))
    
    vaccinations = Vaccination.query.filter_by(student_id=student_id).order_by(Vaccination.date_given.desc()).all()
    today = date.today()
    
    # Check for upcoming vaccinations and send reminders
    upcoming = [v for v in vaccinations
               if v.next_due_date and (v.next_due_date - today).days <= 7]
    if upcoming and current_user.user_type == 'parent':
        for vaccination in upcoming:
            NotificationService.send_vaccination_reminder(student, vaccination)
            NotificationService.send_vaccination_email(student, vaccination)
        
    return render_template('vaccinations.html', student=student, vaccinations=vaccinations, today=today)

@app.route('/add-vaccination/<int:student_id>', methods=['GET', 'POST'])
@login_required
def add_vaccination(student_id):
    """Add a new vaccination record"""
    student = Student.query.get_or_404(student_id)
    
    # Parents and doctors can add vaccinations
    if current_user.user_type not in ['parent', 'doctor']:
        flash('Access denied.')
        return redirect(url_for('vaccinations', student_id=student_id))
    
    if current_user.user_type == 'parent' and student.parent_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('dashboard'))
    elif current_user.user_type == 'doctor' and student.doctor_id != current_user.user_obj.id:
        flash('Access denied.')
        return redirect(url_for('doctor_dashboard'))
    
    if request.method == 'POST':
        vaccination = Vaccination(
            student_id=student_id,
            vaccine_name=request.form['vaccine_name'],
            date_given=datetime.strptime(request.form['date_given'], '%Y-%m-%d').date(),
            next_due_date=datetime.strptime(request.form['next_due_date'], '%Y-%m-%d').date() if request.form.get('next_due_date') else None,
            batch_number=request.form.get('batch_number'),
            administered_by=request.form.get('administered_by'),
            notes=request.form.get('notes')
        )
        
        db.session.add(vaccination)
        db.session.commit()
        flash('Vaccination record added successfully!')
        
        # Send immediate reminder if due within 7 days
        if vaccination.next_due_date and (vaccination.next_due_date - date.today()).days <= 7:
            NotificationService.send_vaccination_reminder(student, vaccination)
            NotificationService.send_vaccination_email(student, vaccination)
            
        return redirect(url_for('vaccinations', student_id=student_id))
    
    today = date.today()
    return render_template('add_vaccination.html', student=student, today=today)

@app.route('/messages')
@login_required
def messages():
    """View messages"""
    # Get messages where current user is recipient
    received_messages = Message.query.filter_by(
        recipient_type=current_user.user_type,
        recipient_id=current_user.user_obj.id
    ).order_by(Message.sent_date.desc()).all()
    
    # Get messages sent by current user
    sent_messages = Message.query.filter_by(
        sender_type=current_user.user_type,
        sender_id=current_user.user_obj.id
    ).order_by(Message.sent_date.desc()).all()
    
    return render_template('messages.html', received_messages=received_messages, sent_messages=sent_messages)

@app.route('/send-message', methods=['GET', 'POST'])
@login_required
def send_message():
    """Send a new message"""
    if request.method == 'POST':
        # Get recipient info
        recipient_type = request.form['recipient_type']
        recipient_id = int(request.form['recipient_id'])
        student_id = int(request.form['student_id']) if request.form.get('student_id') else None
        
        message = Message(
            sender_type=current_user.user_type,
            sender_id=current_user.user_obj.id,
            recipient_type=recipient_type,
            recipient_id=recipient_id,
            subject=request.form['subject'],
            message=request.form['message'],
            student_id=student_id
        )
        
        db.session.add(message)
        db.session.commit()
        flash('Message sent successfully!')
        return redirect(url_for('messages'))
    
    # Get available recipients based on user type
    recipients = []
    if current_user.user_type == 'parent':
        # Parents can message their children's teachers and doctors
        children = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
        for child in children:
            recipients.append({
                'type': 'teacher',
                'id': child.teacher.id,
                'name': f"{child.teacher.name} (Teacher - {child.name})"
            })
            recipients.append({
                'type': 'doctor',
                'id': child.doctor.id,
                'name': f"{child.doctor.name} (Doctor - {child.name})"
            })
    elif current_user.user_type == 'teacher':
        # Teachers can message their students' parents and doctors
        students = Student.query.filter_by(teacher_id=current_user.user_obj.id).all()
        for student in students:
            recipients.append({
                'type': 'parent',
                'id': student.parent.id,
                'name': f"{student.parent.username} (Parent - {student.name})"
            })
            recipients.append({
                'type': 'doctor',
                'id': student.doctor.id,
                'name': f"{student.doctor.name} (Doctor - {student.name})"
            })
    elif current_user.user_type == 'doctor':
        # Doctors can message their patients' parents and teachers
        patients = Student.query.filter_by(doctor_id=current_user.user_obj.id).all()
        for patient in patients:
            recipients.append({
                'type': 'parent',
                'id': patient.parent.id,
                'name': f"{patient.parent.username} (Parent - {patient.name})"
            })
            recipients.append({
                'type': 'teacher',
                'id': patient.teacher.id,
                'name': f"{patient.teacher.name} (Teacher - {patient.name})"
            })
    
    return render_template('send_message.html', recipients=recipients)

def populate_database():
    """Populate the database with sample data"""
    with app.app_context():
        # Create schools
        schools_data = [
            {'name': 'Lincoln Elementary School', 'address': '123 Main St, City A'},
            {'name': 'Roosevelt Middle School', 'address': '456 Oak Ave, City B'},
            {'name': 'Washington High School', 'address': '789 Pine Rd, City C'},
            {'name': 'Jefferson Academy', 'address': '321 Elm St, City D'},
            {'name': 'Madison Preparatory', 'address': '654 Maple Dr, City E'}
        ]
        
        for school_data in schools_data:
            school = School(**school_data)
            db.session.add(school)
        db.session.commit()
        
        # Create teachers (5 per school)
        teachers_data = [
            # Lincoln Elementary School teachers
            {'name': 'Sarah Johnson', 'email': 'sarah.johnson@lincoln.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Mathematics', 'school_id': 1},
            {'name': 'Michael Chen', 'email': 'michael.chen@lincoln.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Science', 'school_id': 1},
            {'name': 'Emily Davis', 'email': 'emily.davis@lincoln.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'English', 'school_id': 1},
            {'name': 'David Wilson', 'email': 'david.wilson@lincoln.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'History', 'school_id': 1},
            {'name': 'Lisa Brown', 'email': 'lisa.brown@lincoln.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Art', 'school_id': 1},
            
            # Roosevelt Middle School teachers
            {'name': 'Robert Taylor', 'email': 'robert.taylor@roosevelt.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Mathematics', 'school_id': 2},
            {'name': 'Jennifer Garcia', 'email': 'jennifer.garcia@roosevelt.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Science', 'school_id': 2},
            {'name': 'Christopher Martinez', 'email': 'christopher.martinez@roosevelt.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'English', 'school_id': 2},
            {'name': 'Amanda Rodriguez', 'email': 'amanda.rodriguez@roosevelt.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'History', 'school_id': 2},
            {'name': 'Kevin Lee', 'email': 'kevin.lee@roosevelt.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Physical Education', 'school_id': 2},
            
            # Washington High School teachers
            {'name': 'Michelle White', 'email': 'michelle.white@washington.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Mathematics', 'school_id': 3},
            {'name': 'Steven Anderson', 'email': 'steven.anderson@washington.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Science', 'school_id': 3},
            {'name': 'Nicole Thomas', 'email': 'nicole.thomas@washington.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'English', 'school_id': 3},
            {'name': 'Daniel Jackson', 'email': 'daniel.jackson@washington.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'History', 'school_id': 3},
            {'name': 'Rachel Moore', 'email': 'rachel.moore@washington.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Music', 'school_id': 3},
            
            # Jefferson Academy teachers
            {'name': 'Andrew Thompson', 'email': 'andrew.thompson@jefferson.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Mathematics', 'school_id': 4},
            {'name': 'Jessica Clark', 'email': 'jessica.clark@jefferson.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Science', 'school_id': 4},
            {'name': 'Matthew Lewis', 'email': 'matthew.lewis@jefferson.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'English', 'school_id': 4},
            {'name': 'Stephanie Hall', 'email': 'stephanie.hall@jefferson.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'History', 'school_id': 4},
            {'name': 'Ryan Young', 'email': 'ryan.young@jefferson.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Computer Science', 'school_id': 4},
            
            # Madison Preparatory teachers
            {'name': 'Lauren King', 'email': 'lauren.king@madison.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Mathematics', 'school_id': 5},
            {'name': 'Brandon Wright', 'email': 'brandon.wright@madison.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Science', 'school_id': 5},
            {'name': 'Ashley Lopez', 'email': 'ashley.lopez@madison.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'English', 'school_id': 5},
            {'name': 'Joshua Hill', 'email': 'joshua.hill@madison.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'History', 'school_id': 5},
            {'name': 'Megan Scott', 'email': 'megan.scott@madison.edu', 'password_hash': generate_password_hash('teacher123'), 'subject': 'Foreign Languages', 'school_id': 5}
        ]
        
        for teacher_data in teachers_data:
            teacher = Teacher(**teacher_data)
            db.session.add(teacher)
        db.session.commit()
        
        # Create doctors (pediatricians)
        doctors_data = [
            {'name': 'Dr. Sarah Williams', 'email': 'sarah.williams@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'General Pediatrics', 'rating': 4.8, 'experience_years': 15},
            {'name': 'Dr. James Miller', 'email': 'james.miller@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Cardiology', 'rating': 4.9, 'experience_years': 20},
            {'name': 'Dr. Maria Garcia', 'email': 'maria.garcia@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Neurology', 'rating': 4.7, 'experience_years': 18},
            {'name': 'Dr. Robert Johnson', 'email': 'robert.johnson@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Oncology', 'rating': 4.9, 'experience_years': 25},
            {'name': 'Dr. Jennifer Davis', 'email': 'jennifer.davis@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Endocrinology', 'rating': 4.6, 'experience_years': 12},
            {'name': 'Dr. Michael Brown', 'email': 'michael.brown@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Surgery', 'rating': 4.8, 'experience_years': 22},
            {'name': 'Dr. Lisa Wilson', 'email': 'lisa.wilson@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Dermatology', 'rating': 4.5, 'experience_years': 10},
            {'name': 'Dr. David Martinez', 'email': 'david.martinez@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Psychiatry', 'rating': 4.7, 'experience_years': 16},
            {'name': 'Dr. Emily Taylor', 'email': 'emily.taylor@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Immunology', 'rating': 4.8, 'experience_years': 19},
            {'name': 'Dr. Christopher Anderson', 'email': 'christopher.anderson@pediatrics.com', 'password_hash': generate_password_hash('doctor123'), 'specialization': 'Pediatric Emergency Medicine', 'rating': 4.6, 'experience_years': 14}
        ]
        
        for doctor_data in doctors_data:
            doctor = Doctor(**doctor_data)
            db.session.add(doctor)
        db.session.commit()
        
        # Create sample parents with children
        parents_data = [
            {'username': 'john_smith', 'email': 'john.smith@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'sarah_jones', 'email': 'sarah.jones@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'mike_wilson', 'email': 'mike.wilson@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'lisa_brown', 'email': 'lisa.brown@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'david_garcia', 'email': 'david.garcia@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'emily_davis', 'email': 'emily.davis@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'robert_taylor', 'email': 'robert.taylor@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'jennifer_lee', 'email': 'jennifer.lee@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'chris_martinez', 'email': 'chris.martinez@email.com', 'password_hash': generate_password_hash('parent123')},
            {'username': 'amanda_rodriguez', 'email': 'amanda.rodriguez@email.com', 'password_hash': generate_password_hash('parent123')}
        ]
        
        for parent_data in parents_data:
            parent = Parent(**parent_data)
            db.session.add(parent)
        db.session.commit()
        
        # Create children and assign them to random teachers and doctors
        import random
        
        children_data = [
            {'name': 'Emma Smith', 'age': 8},
            {'name': 'Liam Smith', 'age': 12},
            {'name': 'Sophia Jones', 'age': 6},
            {'name': 'Noah Wilson', 'age': 15},
            {'name': 'Olivia Brown', 'age': 10},
            {'name': 'William Garcia', 'age': 7},
            {'name': 'Ava Davis', 'age': 13},
            {'name': 'James Taylor', 'age': 9},
            {'name': 'Isabella Lee', 'age': 11},
            {'name': 'Benjamin Martinez', 'age': 14},
            {'name': 'Mia Rodriguez', 'age': 5},
            {'name': 'Lucas Anderson', 'age': 16},
            {'name': 'Charlotte Thompson', 'age': 8},
            {'name': 'Mason White', 'age': 12},
            {'name': 'Amelia Clark', 'age': 7}
        ]
        
        # Get all teachers and doctors for random assignment
        all_teachers = Teacher.query.all()
        all_doctors = Doctor.query.all()
        all_parents = Parent.query.all()
        
        for i, child_data in enumerate(children_data):
            # Randomly assign to a parent, teacher, and doctor
            parent = random.choice(all_parents)
            teacher = random.choice(all_teachers)
            doctor = random.choice(all_doctors)
            
            student = Student(
                name=child_data['name'],
                age=child_data['age'],
                parent_id=parent.id,
                teacher_id=teacher.id,
                doctor_id=doctor.id
            )
            db.session.add(student)
        
        db.session.commit()

# FHIR API Endpoints
@app.route('/fhir/Patient/<int:student_id>', methods=['GET'])
@login_required
def get_fhir_patient(student_id):
    """Get FHIR Patient resource for student"""
    student = Student.query.get_or_404(student_id)
    # Verify access permissions
    if not _check_student_access(student):
        abort(403)
    return jsonify(student.fhir_patient().dict())

@app.route('/fhir/Observation/<int:record_id>', methods=['GET'])
@login_required
def get_fhir_observation(record_id):
    """Get FHIR Observation resource for health record"""
    record = HealthRecord.query.get_or_404(record_id)
    student = Student.query.get_or_404(record.student_id)
    # Verify access permissions
    if not _check_student_access(student):
        abort(403)
    return jsonify(record.fhir_observation().dict())

@app.route('/fhir/Patient/<int:student_id>', methods=['PUT'])
@login_required
def import_fhir_patient(student_id):
    """Import FHIR Patient resource to update student"""
    student = Student.query.get_or_404(student_id)
    if not _check_student_access(student):
        abort(403)
    
    try:
        data = request.get_json()
        patient = Patient.parse_obj(data)
        # Update student from FHIR data
        if patient.name and len(patient.name) > 0:
            student.name = ' '.join(patient.name[0].given + [patient.name[0].family])
        if patient.birthDate:
            birth_date = datetime.strptime(patient.birthDate, '%Y-%m-%d').date()
            student.age = (date.today() - birth_date).days // 365
        db.session.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

def _check_student_access(student):
    """Check if current user has access to student"""
    if current_user.user_type == 'parent':
        return student.parent_id == current_user.user_obj.id
    elif current_user.user_type == 'teacher':
        return student.teacher_id == current_user.user_obj.id
    elif current_user.user_type == 'doctor':
        return student.doctor_id == current_user.user_obj.id
    return False

# Notification Model
class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_type = db.Column(db.String(20), nullable=False)  # 'parent', 'teacher', 'doctor'
    user_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(20), default='info')  # 'info', 'success', 'warning', 'danger'
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/notification-stream', endpoint='notification_stream_endpoint')
@login_required
def notification_stream():
    """Stream notifications for authenticated users"""
    def event_stream():
        last_id = 0
        while True:
            try:
                # Check authentication status safely
                if not hasattr(current_user, 'is_authenticated') or not current_user.is_authenticated:
                    app.logger.debug("Unauthenticated access to notification stream")
                    break

                # Verify user object exists
                if not hasattr(current_user, 'user_obj') or not hasattr(current_user.user_obj, 'id'):
                    app.logger.error("Invalid user object in notification stream")
                    break

                # SQLAlchemy 2.0 compatible query
                stmt = (
                    select(Notification)
                    .where(Notification.user_type == current_user.user_type)
                    .where(Notification.user_id == current_user.user_obj.id)
                    .where(Notification.id > last_id)
                    .order_by(Notification.created_at.desc())
                    .limit(10)
                )
                notifications = db.session.execute(stmt).scalars().all()

                if notifications:
                    last_id = notifications[0].id
                    for notification in notifications:
                        data = json.dumps({
                            'title': notification.title,
                            'message': notification.message,
                            'type': notification.notification_type
                        })
                        yield f"data: {data}\n\n"

                time.sleep(5)  # Poll every 5 seconds

            except Exception as e:
                app.logger.error(f"Notification stream error: {str(e)}")
                break

    # Verify user object exists
    if not hasattr(current_user, 'user_obj') or not hasattr(current_user.user_obj, 'id'):
        app.logger.error("Invalid user object in notification stream")
        return jsonify({"error": "Invalid user"}), 400

    try:
        return Response(event_stream(), mimetype="text/event-stream")
    except Exception as e:
        app.logger.error(f"Notification stream setup failed: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

def create_notification(user_type, user_id, title, message, notification_type='info'):
    """Helper to create and send a notification"""
    notification = Notification(
        user_type=user_type,
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type
    )
    db.session.add(notification)
    db.session.commit()
    return notification

# Register First Aid Blueprint after all models are defined
def register_blueprints():
    """Register all blueprints with the app"""
    try:
        from first_aid.routes import first_aid_bp
        app.register_blueprint(first_aid_bp)
        print("✅ First Aid blueprint registered successfully!")
    except Exception as e:
        print(f"⚠️  Error registering First Aid blueprint: {str(e)}")

# Register blueprints
register_blueprints()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Note: Database is already populated with data from Neon
        print("✅ Connected to Neon database!")
    app.run(debug=True)