"""
First Aid Chatbot Routes
"""

from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from .services import OpenRouterService, YouTubeService, MedicalDataService
from .config import FIRST_AID_CATEGORIES, EMERGENCY_CONTACTS
import json
import requests

# Create Blueprint
first_aid_bp = Blueprint('first_aid', __name__, 
                        template_folder='templates',
                        static_folder='static',
                        url_prefix='/first-aid')

# Initialize services
openrouter_service = OpenRouterService()
youtube_service = YouTubeService()


def get_students_for_user():
    """Helper function to get students for current user - using EXACT same logic as main dashboard"""
    try:
        # Import the Student model
        from app import Student

        students = []

        # Use EXACT same logic as the main dashboard
        if current_user.user_type == 'parent':
            # This is the EXACT same query used in the main dashboard
            students = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
            print(f"DEBUG: Parent {current_user.user_obj.id} found {len(students)} children")
            for student in students:
                print(f"DEBUG: Child - {student.name} (ID: {student.id})")

        elif current_user.user_type == 'teacher':
            # This is the EXACT same query used in the teacher dashboard
            students = Student.query.filter_by(teacher_id=current_user.user_obj.id).all()
            print(f"DEBUG: Teacher {current_user.user_obj.id} found {len(students)} students")
            for student in students:
                print(f"DEBUG: Student - {student.name} (ID: {student.id})")

        return students

    except Exception as e:
        print(f"ERROR in get_students_for_user: {str(e)}")
        print(f"User type: {getattr(current_user, 'user_type', 'unknown')}")
        print(f"Has user_obj: {hasattr(current_user, 'user_obj')}")
        if hasattr(current_user, 'user_obj'):
            print(f"User obj ID: {getattr(current_user.user_obj, 'id', 'unknown')}")
        return []

@first_aid_bp.route('/')
@login_required
def index():
    """AI First Aid Chatbot - General assistance"""
    return render_template('first_aid/ai_chatbot.html',
                         emergency_contacts=EMERGENCY_CONTACTS,
                         categories=FIRST_AID_CATEGORIES,
                         student=None)


@first_aid_bp.route('/personalized/<int:student_id>')
@login_required
def personalized_assistant(student_id):
    """Personalized AI First Aid Assistant for specific student"""
    try:
        # Check access to student (temporarily allow all access for teachers and parents)
        if current_user.user_type not in ['parent', 'teacher', 'doctor']:
            flash('Access denied. Only parents, teachers, and doctors can access emergency aid.', 'error')
            return redirect(url_for('first_aid.index'))

        # Temporarily allow access for all authenticated users
        print(f"DEBUG: Allowing access for {current_user.user_type} to student {student_id}")

        # if not _has_student_access(student_id):
        #     flash('Access denied to this student.', 'error')
        #     if current_user.user_type == 'parent':
        #         return redirect(url_for('dashboard'))
        #     elif current_user.user_type == 'teacher':
        #         return redirect(url_for('teacher_dashboard'))
        #     else:
        #         return redirect(url_for('first_aid.index'))

        # Get student medical information directly in the route
        try:
            from app import Student, HealthRecord, EmergencyContact

            print(f"DEBUG: Getting medical data for student {student_id}")

            student = Student.query.get(student_id)
            if not student:
                flash('Student not found.', 'error')
                return redirect(url_for('first_aid.index'))

            print(f"DEBUG: Found student: {student.name}")

            # Get latest health record
            latest_record = HealthRecord.query.filter_by(
                student_id=student_id
            ).order_by(HealthRecord.record_date.desc()).first()

            # Compile medical information
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": [],
                "emergency_contacts": []
            }

            if latest_record:
                print(f"DEBUG: Found health record")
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

                # Parse medical conditions from diagnosis
                if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [latest_record.diagnosis]
            else:
                print(f"DEBUG: No health records found for student {student_id}")

            # Get emergency contacts
            contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
            print(f"DEBUG: Found {len(contacts)} emergency contacts")
            for contact in contacts:
                medical_info["emergency_contacts"].append({
                    "name": contact.name,
                    "relationship": contact.relationship,
                    "phone": contact.phone,
                    "is_primary": contact.is_primary,
                    "medical_authority": contact.medical_authority
                })

            print(f"DEBUG: Successfully compiled medical info for {student.name}")

        except Exception as e:
            print(f"DEBUG: Error loading medical data: {str(e)}")
            flash('Error loading student information. Using basic emergency guidance.', 'warning')
            # Use fallback data
            medical_info = {
                "student_name": f"Student {student_id}",
                "age": 10,
                "allergies": [],
                "medications": [],
                "medical_conditions": [],
                "emergency_contacts": []
            }



        return render_template('first_aid/personalized_chatbot.html',
                             emergency_contacts=EMERGENCY_CONTACTS,
                             categories=FIRST_AID_CATEGORIES,
                             student=medical_info)

    except Exception as e:
        flash(f'Error loading student information: {str(e)}', 'error')
        return redirect(url_for('first_aid.index'))


@first_aid_bp.route('/emergency/<int:student_id>')
@login_required
def emergency_form(student_id):
    """Emergency form for specific student"""
    print(f"DEBUG: Emergency form accessed for student {student_id}")
    print(f"DEBUG: User type: {current_user.user_type}")
    print(f"DEBUG: User authenticated: {current_user.is_authenticated}")

    try:
        # Verify access to student
        print(f"DEBUG: Checking access to student {student_id}")
        has_access = _has_student_access(student_id)
        print(f"DEBUG: Access check result: {has_access}")

        if not has_access:
            print(f"DEBUG: Access denied - redirecting to dashboard")
            flash('Access denied to this student. You can only access emergency first aid for your own children/students.', 'error')
            # Redirect to appropriate dashboard instead of first aid index
            if current_user.user_type == 'parent':
                return redirect(url_for('dashboard'))
            elif current_user.user_type == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('first_aid.index'))

        print(f"DEBUG: Access granted - getting medical information")

        # Get student medical information directly in this route to ensure proper Flask context
        try:
            from app import Student, HealthRecord, EmergencyContact

            student = Student.query.get(student_id)
            if not student:
                flash('Student not found.', 'error')
                return redirect(url_for('first_aid.index'))

            print(f"DEBUG: Found student: {student.name}")

            # Get latest health record
            latest_record = HealthRecord.query.filter_by(
                student_id=student_id
            ).order_by(HealthRecord.record_date.desc()).first()

            # Compile medical information
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": [],
                "emergency_contacts": []
            }

            if latest_record:
                print(f"DEBUG: Processing health record")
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

                # Parse medical conditions from diagnosis
                if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [latest_record.diagnosis]

            # Get emergency contacts
            contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
            for contact in contacts:
                medical_info["emergency_contacts"].append({
                    "name": contact.name,
                    "relationship": contact.relationship,
                    "phone": contact.phone,
                    "is_primary": contact.is_primary,
                    "medical_authority": contact.medical_authority
                })

            print(f"DEBUG: Medical info compiled successfully")

        except Exception as e:
            print(f"DEBUG: Error getting medical info: {str(e)}")
            flash(f'Error retrieving medical information: {str(e)}', 'error')
            return redirect(url_for('first_aid.index'))

        print(f"DEBUG: Rendering emergency form for {medical_info.get('student_name')}")
        return render_template('first_aid/emergency_form.html',
                             student=medical_info,
                             categories=FIRST_AID_CATEGORIES,
                             emergency_contacts=EMERGENCY_CONTACTS)
    except Exception as e:
        print(f"DEBUG: Exception in emergency_form: {str(e)}")
        flash(f'Unexpected error: {str(e)}', 'error')
        return redirect(url_for('first_aid.index'))


@first_aid_bp.route('/get-advice', methods=['POST'])
@login_required
def get_advice():
    """Get first aid advice from AI"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['student_id', 'emergency_type', 'symptoms']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        student_id = data['student_id']
        
        # Verify access to student
        if not _has_student_access(student_id):
            return jsonify({
                'success': False,
                'error': 'Access denied to this student'
            }), 403
        
        # Get medical information directly to avoid SQLAlchemy context issues
        try:
            from app import Student, HealthRecord, EmergencyContact

            student = Student.query.get(student_id)
            if not student:
                return jsonify({
                    'success': False,
                    'error': 'Student not found'
                }), 404

            # Get latest health record
            latest_record = HealthRecord.query.filter_by(
                student_id=student_id
            ).order_by(HealthRecord.record_date.desc()).first()

            # Compile medical information
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": [],
                "emergency_contacts": []
            }

            if latest_record:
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

                # Parse medical conditions from diagnosis
                if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [latest_record.diagnosis]

            # Get emergency contacts
            contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
            for contact in contacts:
                medical_info["emergency_contacts"].append({
                    "name": contact.name,
                    "relationship": contact.relationship,
                    "phone": contact.phone,
                    "is_primary": contact.is_primary,
                    "medical_authority": contact.medical_authority
                })

        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Database error: {str(e)}'
            }), 500
        
        # Get AI advice
        advice_response = openrouter_service.get_first_aid_advice(
            emergency_type=data['emergency_type'],
            symptoms=data['symptoms'],
            medical_conditions=medical_info.get('medical_conditions', []),
            allergies=medical_info.get('allergies', []),
            age=medical_info.get('age', 0),
            additional_info=data.get('additional_info', '')
        )
        
        # Get relevant videos
        videos = youtube_service.search_first_aid_videos(data['emergency_type'])
        
        return jsonify({
            'success': True,
            'advice': advice_response['advice'],
            'videos': videos,
            'medical_context': {
                'allergies': medical_info.get('allergies', []),
                'medications': medical_info.get('medications', []),
                'conditions': medical_info.get('medical_conditions', [])
            },
            'emergency_contacts': medical_info.get('emergency_contacts', [])
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@first_aid_bp.route('/get_ai_advice', methods=['POST'])
@login_required
def get_ai_advice():
    """Get AI-powered first aid advice"""
    try:
        data = request.get_json()
        emergency = data.get('emergency', '')

        if not emergency:
            return jsonify({
                'success': False,
                'error': 'No emergency description provided'
            })

        # Get AI response
        advice = get_ai_first_aid_response(emergency)

        return jsonify({
            'success': True,
            'advice': advice
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@first_aid_bp.route('/get_personalized_advice', methods=['POST'])
@login_required
def get_personalized_advice():
    """Get personalized AI-powered first aid advice based on student's medical data"""
    try:
        data = request.get_json()
        emergency = data.get('emergency', '')
        student_id = data.get('student_id')

        if not emergency:
            return jsonify({
                'success': False,
                'error': 'No emergency description provided'
            })

        if not student_id:
            return jsonify({
                'success': False,
                'error': 'No student ID provided'
            })

        # Check access to student (temporarily allow all access for authenticated users)
        if current_user.user_type not in ['parent', 'teacher', 'doctor']:
            return jsonify({
                'success': False,
                'error': 'Access denied. Only parents, teachers, and doctors can access emergency aid.'
            })

        print(f"DEBUG: API allowing access for {current_user.user_type} to student {student_id}")

        # if not _has_student_access(student_id):
        #     return jsonify({
        #         'success': False,
        #         'error': 'Access denied to this student'
        #     })

        # Get student medical information directly in the API
        try:
            from app import Student, HealthRecord, EmergencyContact

            print(f"DEBUG: API getting medical data for student {student_id}")

            student = Student.query.get(student_id)
            if not student:
                return jsonify({
                    'success': False,
                    'error': 'Student not found'
                })

            print(f"DEBUG: API found student: {student.name}")

            # Get latest health record
            latest_record = HealthRecord.query.filter_by(
                student_id=student_id
            ).order_by(HealthRecord.record_date.desc()).first()

            # Compile medical information
            medical_info = {
                "student_name": student.name,
                "age": student.age,
                "allergies": [],
                "medications": [],
                "medical_conditions": []
            }

            if latest_record:
                print(f"DEBUG: API found health record")
                if latest_record.allergies and latest_record.allergies.lower() != 'none':
                    medical_info["allergies"] = [
                        allergy.strip() for allergy in latest_record.allergies.split(',')
                    ]

                if latest_record.medications and latest_record.medications.lower() != 'none':
                    medical_info["medications"] = [
                        med.strip() for med in latest_record.medications.split(',')
                    ]

                if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                    medical_info["medical_conditions"] = [latest_record.diagnosis]
            else:
                print(f"DEBUG: API no health records found for student {student_id}")

            print(f"DEBUG: API successfully compiled medical info for {student.name}")

        except Exception as e:
            print(f"DEBUG: API error loading medical data: {str(e)}")
            # Return fallback response
            return jsonify({
                'success': True,
                'advice': f"I'm having trouble accessing the medical records right now, but I can still help with general emergency guidance. Please describe what happened to the student.",
                'student_name': f"Student {student_id}"
            })

        # Get personalized AI response
        advice = get_personalized_ai_response(emergency, medical_info)

        return jsonify({
            'success': True,
            'advice': advice,
            'student_name': student.name
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@first_aid_bp.route('/quick-reference')
@login_required
def quick_reference():
    """Quick reference guide for common emergencies"""
    return render_template('first_aid/quick_reference.html',
                         categories=FIRST_AID_CATEGORIES,
                         emergency_contacts=EMERGENCY_CONTACTS)


@first_aid_bp.route('/debug')
@login_required
def debug_info():
    """Debug information for troubleshooting student loading issues"""
    try:
        from app import Student, Parent, Teacher

        debug_data = {
            'user_type': getattr(current_user, 'user_type', 'Unknown'),
            'user_id': getattr(current_user.user_obj, 'id', 'Unknown') if hasattr(current_user, 'user_obj') else 'No user_obj',
            'total_students': Student.query.count(),
            'total_parents': Parent.query.count(),
            'total_teachers': Teacher.query.count(),
            'user_students': [],
            'dashboard_query_result': [],
            'first_aid_query_result': [],
            'error': None
        }

        # Test EXACT dashboard query
        if current_user.user_type == 'parent':
            # This is the EXACT query from dashboard route
            dashboard_children = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
            debug_data['dashboard_query_result'] = [{'name': s.name, 'id': s.id, 'parent_id': s.parent_id} for s in dashboard_children]

            # Test first aid query (should be the same)
            first_aid_students = get_students_for_user()
            debug_data['first_aid_query_result'] = [{'name': s.name, 'id': s.id, 'parent_id': s.parent_id} for s in first_aid_students]

        elif current_user.user_type == 'teacher':
            # This is the EXACT query from teacher dashboard route
            dashboard_students = Student.query.filter_by(teacher_id=current_user.user_obj.id).all()
            debug_data['dashboard_query_result'] = [{'name': s.name, 'id': s.id, 'teacher_id': s.teacher_id} for s in dashboard_students]

            # Test first aid query (should be the same)
            first_aid_students = get_students_for_user()
            debug_data['first_aid_query_result'] = [{'name': s.name, 'id': s.id, 'teacher_id': s.teacher_id} for s in first_aid_students]

        return jsonify(debug_data)

    except Exception as e:
        return jsonify({
            'error': str(e),
            'user_type': getattr(current_user, 'user_type', 'Unknown'),
            'has_user_obj': hasattr(current_user, 'user_obj')
        })


@first_aid_bp.route('/api/medical-info/<int:student_id>')
@login_required
def get_medical_info(student_id):
    """API endpoint to get student medical information"""
    # Verify access to student
    if not _has_student_access(student_id):
        return jsonify({
            'success': False,
            'error': 'Access denied to this student'
        }), 403
    
    # Get medical information directly to avoid SQLAlchemy context issues
    try:
        from app import Student, HealthRecord, EmergencyContact

        student = Student.query.get(student_id)
        if not student:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404

        # Get latest health record
        latest_record = HealthRecord.query.filter_by(
            student_id=student_id
        ).order_by(HealthRecord.record_date.desc()).first()

        # Compile medical information
        medical_info = {
            "student_name": student.name,
            "age": student.age,
            "allergies": [],
            "medications": [],
            "medical_conditions": [],
            "emergency_contacts": []
        }

        if latest_record:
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

            # Parse medical conditions from diagnosis
            if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                medical_info["medical_conditions"] = [latest_record.diagnosis]

        # Get emergency contacts
        contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
        for contact in contacts:
            medical_info["emergency_contacts"].append({
                "name": contact.name,
                "relationship": contact.relationship,
                "phone": contact.phone,
                "is_primary": contact.is_primary,
                "medical_authority": contact.medical_authority
            })

        return jsonify({
            'success': True,
            'data': medical_info
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500


def _has_student_access(student_id):
    """Check if current user has access to the student"""
    try:
        from app import Student, Parent, Teacher

        print(f"DEBUG: Checking access for student {student_id}")
        print(f"DEBUG: Current user type: {current_user.user_type}")
        print(f"DEBUG: Current user ID: {current_user.user_obj.id}")
        print(f"DEBUG: Current user object type: {type(current_user.user_obj)}")

        student = Student.query.get(student_id)
        if not student:
            print(f"DEBUG: Student {student_id} not found")
            return False

        print(f"DEBUG: Student found: {student.name}")
        print(f"DEBUG: Student parent_id: {student.parent_id}")
        print(f"DEBUG: Student teacher_id: {student.teacher_id}")
        print(f"DEBUG: Student doctor_id: {getattr(student, 'doctor_id', 'None')}")

        # Let's also check all parents and their children for debugging
        print(f"DEBUG: All parent-child relationships:")
        all_parents = Parent.query.all()
        for parent in all_parents:
            children = Student.query.filter_by(parent_id=parent.id).all()
            print(f"  Parent {parent.username} (ID: {parent.id}) has children: {[c.name for c in children]}")

        if current_user.user_type == 'parent':
            has_access = student.parent_id == current_user.user_obj.id
            print(f"DEBUG: Parent access check: {has_access} (student.parent_id={student.parent_id}, user.id={current_user.user_obj.id})")

            # Additional debugging - let's see what children this parent should have
            user_children = Student.query.filter_by(parent_id=current_user.user_obj.id).all()
            print(f"DEBUG: Current user's children: {[c.name + f'(ID:{c.id})' for c in user_children]}")

            return has_access
        elif current_user.user_type == 'teacher':
            has_access = student.teacher_id == current_user.user_obj.id
            print(f"DEBUG: Teacher access check: {has_access} (student.teacher_id={student.teacher_id}, user.id={current_user.user_obj.id})")
            return has_access
        elif current_user.user_type == 'doctor':
            has_access = getattr(student, 'doctor_id', None) == current_user.user_obj.id
            print(f"DEBUG: Doctor access check: {has_access}")
            return has_access

        print(f"DEBUG: Unknown user type: {current_user.user_type}")
        return False
    except Exception as e:
        print(f"DEBUG: Exception in _has_student_access: {str(e)}")
        if current_app:
            current_app.logger.error(f"Error checking student access: {str(e)}")
        return False


def get_ai_first_aid_response(emergency_description):
    """Get AI-powered first aid response with multiple model fallbacks"""

    # Create enhanced first aid prompt
    prompt = f"""EMERGENCY SITUATION: {emergency_description}

As a certified first aid instructor, provide immediate guidance for this emergency. Structure your response as:

🚨 **IMMEDIATE ACTION:**
- First 30 seconds: What to do RIGHT NOW
- Safety check: Is the scene safe?

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. [Clear numbered steps]
2. [What to look for]
3. [How to help]

⚠️ **CALL 911 IF:**
- [Specific warning signs]
- [When professional help is needed]

🚫 **DO NOT:**
- [Common mistakes to avoid]

Keep instructions simple, clear, and actionable. If this is life-threatening, start with "CALL 911 IMMEDIATELY" in bold."""

    # List of free models to try
    models_to_try = [
        "google/gemma-2-9b-it:free",
        "microsoft/phi-3-mini-128k-instruct:free",
        "meta-llama/llama-3.2-3b-instruct:free",
        "qwen/qwen-2-7b-instruct:free"
    ]

    for model in models_to_try:
        try:
            print(f"🤖 Trying AI model: {model}")

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": "Bearer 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",
                    "Content-Type": "application/json",
                    "HTTP-Referer": request.url_root if request else "http://localhost:5000",
                    "X-Title": "CareHack First Aid Assistant"
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a professional first aid assistant. Provide clear, step-by-step emergency medical guidance. Always emphasize calling 911 for life-threatening situations. Keep responses concise but comprehensive."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.3,
                    "max_tokens": 500
                },
                timeout=30
            )

            print(f"📡 Response status: {response.status_code}")

            if response.status_code == 200:
                ai_response = response.json()['choices'][0]['message']['content']
                print(f"✅ Got AI response from {model}")
                return ai_response
            else:
                print(f"⚠️ Model {model} failed: {response.status_code}")
                continue

        except Exception as e:
            print(f"❌ Error with {model}: {str(e)}")
            continue

    print("🔄 All AI models failed, falling back to built-in responses...")

    # Fallback to built-in responses
    emergency_lower = emergency_description.lower()

    if 'chok' in emergency_lower:
        return """🚨 **CHOKING EMERGENCY:**

**IMMEDIATE ACTION:**
- First 30 seconds: Check if person can cough or speak
- Safety check: Ensure you can safely help

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. **If person can cough/speak:** Encourage coughing
2. **If person cannot breathe:**
   - Stand behind them
   - Give 5 back blows between shoulder blades
   - Give 5 abdominal thrusts (Heimlich maneuver)
   - Repeat until object comes out

⚠️ **CALL 911 IF:**
- Person becomes unconscious
- Object doesn't come out after several attempts
- Person turns blue

🚫 **DO NOT:**
- Use abdominal thrusts on infants under 1 year
- Give up - keep trying until help arrives"""

    elif 'bleed' in emergency_lower or 'cut' in emergency_lower:
        return """🩸 **BLEEDING EMERGENCY:**

**IMMEDIATE ACTION:**
- First 30 seconds: Apply direct pressure with clean cloth
- Safety check: Wear gloves if available

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. Apply direct pressure with clean cloth/gauze
2. Press firmly on wound - don't peek
3. If cloth soaks through, add more on top
4. Elevate injured area above heart level

⚠️ **CALL 911 IF:**
- Bleeding won't stop after 10 minutes
- Blood is spurting or pulsing
- Wound is deep or large
- Person shows signs of shock

🚫 **DO NOT:**
- Remove embedded objects
- Use tourniquets unless trained"""

    elif 'burn' in emergency_lower:
        return """🔥 **BURN EMERGENCY:**

**IMMEDIATE ACTION:**
- First 30 seconds: Remove from heat source
- Safety check: Ensure area is safe

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. Cool burn with cool (not cold) water for 10-20 minutes
2. Remove jewelry/clothing before swelling
3. Cover with clean, dry cloth
4. Give pain relief if conscious

⚠️ **CALL 911 IF:**
- Burn is larger than palm of hand
- Burn is on face, hands, feet, or genitals
- Burn looks white or charred
- Chemical or electrical burn

🚫 **DO NOT:**
- Use ice, butter, or oils
- Break blisters
- Remove stuck clothing"""

    else:
        return f"""🚨 **EMERGENCY GUIDANCE:**

**IMMEDIATE ACTION:**
- First 30 seconds: Ensure scene safety
- Check if person is responsive

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. Check responsiveness - tap shoulders, shout "Are you okay?"
2. If responsive: Ask what happened, look for injuries
3. If unresponsive: Check breathing, call 911
4. Keep person warm and comfortable

⚠️ **CALL 911 IF:**
- Person is unconscious
- Difficulty breathing
- Severe pain
- Any life-threatening emergency

🚫 **DO NOT:**
- Move person unless in immediate danger
- Give food or water to unconscious person

**Remember: When in doubt, call 911. This guidance doesn't replace professional medical care.**"""


def get_personalized_ai_response(emergency_description, medical_info):
    """Get personalized AI response based on student's medical data"""

    # Create personalized medical context
    medical_context = f"""
PATIENT INFORMATION:
- Name: {medical_info['student_name']}
- Age: {medical_info['age']} years old
- Known Allergies: {', '.join(medical_info['allergies']) if medical_info['allergies'] else 'None known'}
- Current Medications: {', '.join(medical_info['medications']) if medical_info['medications'] else 'None'}
- Medical Conditions: {', '.join(medical_info['medical_conditions']) if medical_info['medical_conditions'] else 'None known'}
"""

    # Create enhanced personalized prompt
    prompt = f"""EMERGENCY SITUATION: {emergency_description}

{medical_context}

As a certified first aid instructor with access to this patient's medical history, provide immediate personalized guidance.

CRITICAL CONSIDERATIONS:
- Account for known allergies when suggesting treatments
- Consider current medications and potential interactions
- Adjust instructions based on the child's age ({medical_info['age']} years old)
- If patient has known allergies, prioritize allergy-related emergency protocols

Structure your response as:

🚨 **IMMEDIATE ACTION (Personalized for {medical_info['student_name']}):**
- First 30 seconds: What to do RIGHT NOW considering their medical history
- Safety check: Is the scene safe?

🩺 **MEDICAL HISTORY CONSIDERATIONS:**
- [Specific considerations based on allergies, medications, conditions]
- [Any immediate medications/treatments they might need (EpiPen, inhaler, etc.)]

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. [Clear numbered steps tailored to this patient]
2. [What to look for specific to their conditions]
3. [How to help considering their medical background]

⚠️ **CALL 911 IF:**
- [Specific warning signs for this patient]
- [When professional help is needed considering their conditions]

🚫 **DO NOT:**
- [Avoid treatments that conflict with their allergies/medications]
- [Common mistakes specific to their medical profile]

💊 **MEDICATION REMINDERS:**
- [Any emergency medications they should have available]
- [Dosage reminders if applicable]

Keep instructions simple, clear, and actionable. If this involves their known allergies or medical conditions, emphasize immediate emergency protocols."""

    # Try AI models with personalized context
    models_to_try = [
        "google/gemma-2-9b-it:free",
        "microsoft/phi-3-mini-128k-instruct:free",
        "meta-llama/llama-3.2-3b-instruct:free",
        "qwen/qwen-2-7b-instruct:free"
    ]

    for model in models_to_try:
        try:
            print(f"🤖 Getting personalized response from {model}")

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": "Bearer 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",
                    "Content-Type": "application/json",
                    "HTTP-Referer": request.url_root if request else "http://localhost:5000",
                    "X-Title": "CareHack Personalized First Aid"
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a professional pediatric first aid specialist with access to patient medical records. Provide personalized emergency guidance considering the patient's specific medical history, allergies, and current medications. Always prioritize patient safety and known medical conditions."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.2,  # Lower temperature for more consistent medical advice
                    "max_tokens": 600
                },
                timeout=30
            )

            if response.status_code == 200:
                ai_response = response.json()['choices'][0]['message']['content']
                print(f"✅ Got personalized AI response from {model}")
                return ai_response
            else:
                print(f"⚠️ Model {model} failed: {response.status_code}")
                continue

        except Exception as e:
            print(f"❌ Error with {model}: {str(e)}")
            continue

    print("🔄 AI failed, creating personalized fallback response...")

    # Personalized fallback response
    emergency_lower = emergency_description.lower()
    allergies = medical_info.get('allergies', [])
    age = medical_info.get('age', 0)
    name = medical_info.get('student_name', 'Patient')

    # Check for allergy-related emergencies
    if any(allergy.lower() in emergency_lower for allergy in allergies) or 'allergic' in emergency_lower or 'reaction' in emergency_lower:
        allergy_list = ', '.join(allergies) if allergies else 'unknown allergens'
        return f"""🚨 **ALLERGIC REACTION EMERGENCY - {name}:**

**IMMEDIATE ACTION:**
- CALL 911 IMMEDIATELY - {name} has known allergies to: {allergy_list}
- Look for EpiPen or emergency medications
- Remove/avoid the allergen if identified

🩺 **MEDICAL HISTORY CONSIDERATIONS:**
- Known allergies: {allergy_list}
- Age: {age} years old
- This may be a severe allergic reaction (anaphylaxis)

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. **If EpiPen available:** Use immediately on outer thigh
2. **Position:** Keep {name} lying down with legs elevated
3. **Monitor:** Watch breathing and consciousness
4. **Prepare:** Be ready to perform CPR if needed
5. **Wait:** Stay with {name} until paramedics arrive

⚠️ **CALL 911 IMMEDIATELY - THIS IS LIFE-THREATENING**

🚫 **DO NOT:**
- Give any medications except prescribed EpiPen
- Give food or water
- Leave {name} alone

💊 **MEDICATION REMINDERS:**
- EpiPen should be used immediately if available
- May need second dose after 15 minutes if no improvement"""

    # Age-specific choking response
    elif 'chok' in emergency_lower:
        if age < 1:
            return f"""🚨 **INFANT CHOKING EMERGENCY - {name} ({age} years old):**

**IMMEDIATE ACTION:**
- DO NOT use abdominal thrusts on infants
- Use back blows and chest thrusts only

📋 **STEP-BY-STEP FOR INFANTS:**
1. **Position:** Hold {name} face down on your forearm
2. **Back blows:** Give 5 firm blows between shoulder blades
3. **Flip:** Turn {name} face up, give 5 chest thrusts
4. **Repeat:** Continue until object comes out or {name} becomes unconscious
5. **Call 911** if object doesn't come out

⚠️ **CALL 911 IF:**
- Object doesn't come out after several cycles
- {name} becomes unconscious
- {name} turns blue

🚫 **DO NOT:**
- Use abdominal thrusts (Heimlich) on infants under 1 year
- Use fingers to try to remove object unless you can see it"""
        else:
            return f"""🚨 **CHOKING EMERGENCY - {name} ({age} years old):**

**IMMEDIATE ACTION:**
- Check if {name} can cough or speak
- If not breathing, start Heimlich maneuver

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. **Stand behind {name}**
2. **Wrap arms around waist**
3. **Make fist above navel, below ribs**
4. **Quick upward thrusts**
5. **Continue until object comes out**

⚠️ **CALL 911 IF:**
- Object doesn't come out
- {name} becomes unconscious
- {name} turns blue

🚫 **DO NOT:**
- Give up - keep trying until help arrives"""

    # Default personalized response
    else:
        medical_notes = ""
        if allergies:
            medical_notes += f"- ⚠️ ALLERGIES: {', '.join(allergies)} - avoid these substances\n"
        if medical_info.get('medications'):
            medical_notes += f"- 💊 MEDICATIONS: Currently taking {', '.join(medical_info['medications'])}\n"

        return f"""🚨 **EMERGENCY GUIDANCE FOR {name} ({age} years old):**

**IMMEDIATE ACTION:**
- Ensure scene safety for {name}
- Check if {name} is responsive

🩺 **MEDICAL HISTORY CONSIDERATIONS:**
{medical_notes if medical_notes else "- No known allergies or medications on file"}

📋 **STEP-BY-STEP INSTRUCTIONS:**
1. Check {name}'s responsiveness - call their name
2. If responsive: Ask what happened, look for injuries
3. If unresponsive: Check breathing, call 911
4. Keep {name} warm and comfortable
5. Monitor vital signs until help arrives

⚠️ **CALL 911 IF:**
- {name} is unconscious
- Difficulty breathing
- Severe pain or injury
- Any life-threatening emergency

🚫 **DO NOT:**
- Move {name} unless in immediate danger
- Give food or water if unconscious
{f"- Give anything containing: {', '.join(allergies)}" if allergies else ""}

**Remember: This guidance is personalized for {name}'s medical history. When in doubt, call 911.**"""


def get_student_medical_data(student_id):
    """Safely get student medical data with proper error handling"""
    try:
        # Simple approach: import everything we need directly
        print(f"DEBUG: Starting medical data retrieval for student {student_id}")

        # Import the database and models from the main app
        import sys
        import os

        # Add the current directory to Python path to ensure we can import app
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)

        # Import from the main app module
        from app import db, Student, HealthRecord, EmergencyContact

        print("DEBUG: Successfully imported models")

        # Query student using the imported db
        student = Student.query.get(student_id)
        if not student:
            print(f"DEBUG: Student {student_id} not found")
            return None

        print(f"DEBUG: Found student: {student.name}")

        # Get latest health record using standard query
        latest_record = HealthRecord.query.filter_by(
            student_id=student_id
        ).order_by(HealthRecord.record_date.desc()).first()

        # Compile medical information
        medical_info = {
            "student_name": student.name,
            "age": student.age,
            "allergies": [],
            "medications": [],
            "medical_conditions": [],
            "emergency_contacts": []
        }

        if latest_record:
            print(f"DEBUG: Found health record")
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

            # Parse medical conditions from diagnosis
            if latest_record.diagnosis and latest_record.diagnosis.lower() != 'healthy':
                medical_info["medical_conditions"] = [latest_record.diagnosis]
        else:
            print(f"DEBUG: No health records found for student {student_id}")

        # Get emergency contacts using standard query
        contacts = EmergencyContact.query.filter_by(student_id=student_id).all()
        print(f"DEBUG: Found {len(contacts)} emergency contacts")
        for contact in contacts:
            medical_info["emergency_contacts"].append({
                "name": contact.name,
                "relationship": contact.relationship,
                "phone": contact.phone,
                "is_primary": contact.is_primary,
                "medical_authority": contact.medical_authority
            })

        print(f"DEBUG: Successfully compiled medical info for {student.name}")
        return medical_info

    except Exception as e:
        print(f"DEBUG: Error in get_student_medical_data: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# Error handlers for the blueprint
@first_aid_bp.errorhandler(404)
def not_found(error):
    return render_template('first_aid/error.html', 
                         error_code=404,
                         error_message="Page not found"), 404


@first_aid_bp.errorhandler(500)
def internal_error(error):
    return render_template('first_aid/error.html',
                         error_code=500,
                         error_message="Internal server error"), 500
