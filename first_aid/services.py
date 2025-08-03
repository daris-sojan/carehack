"""
First Aid Chatbot Services
"""

import requests
import json
from typing import Dict, List, Optional
from .config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL, YOUTUBE_API_KEY


class OpenRouterService:
    """Service for interacting with OpenRouter API"""
    
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.base_url = OPENROUTER_BASE_URL
        self.model = OPENROUTER_MODEL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",
            "X-Title": "CareHack First Aid Assistant"
        }
    
    def get_first_aid_advice(self, emergency_type: str, symptoms: str, 
                           medical_conditions: List[str], allergies: List[str],
                           age: int, additional_info: str = "") -> Dict:
        """
        Get first aid advice from OpenRouter API
        """
        try:
            # Build the prompt with medical context
            prompt = self._build_first_aid_prompt(
                emergency_type, symptoms, medical_conditions, 
                allergies, age, additional_info
            )
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": """You are a professional first aid assistant. Provide clear, step-by-step emergency first aid instructions. 
                        Always emphasize when to call emergency services. Be concise but thorough. 
                        Consider the person's medical conditions and allergies in your advice.
                        Format your response with clear sections: IMMEDIATE ACTIONS, STEP-BY-STEP INSTRUCTIONS, WHEN TO CALL 911, and IMPORTANT NOTES."""
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.3
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                advice = data['choices'][0]['message']['content']
                return {
                    "success": True,
                    "advice": advice,
                    "emergency_type": emergency_type
                }
            else:
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code}",
                    "advice": self._get_fallback_advice(emergency_type)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "advice": self._get_fallback_advice(emergency_type)
            }
    
    def _build_first_aid_prompt(self, emergency_type: str, symptoms: str,
                               medical_conditions: List[str], allergies: List[str],
                               age: int, additional_info: str) -> str:
        """Build a comprehensive prompt for the AI"""
        
        prompt = f"""EMERGENCY SITUATION: {emergency_type}

PATIENT INFORMATION:
- Age: {age} years old
- Symptoms: {symptoms}
- Medical Conditions: {', '.join(medical_conditions) if medical_conditions else 'None reported'}
- Known Allergies: {', '.join(allergies) if allergies else 'None reported'}
- Additional Information: {additional_info if additional_info else 'None'}

Please provide immediate first aid instructions considering the patient's medical history and allergies. 
Include specific precautions related to their conditions and allergies.
Be very clear about when emergency services should be called.
"""
        return prompt
    
    def _get_fallback_advice(self, emergency_type: str) -> str:
        """Provide basic fallback advice if API fails"""
        fallback_advice = {
            "Allergic Reactions": """
IMMEDIATE ACTIONS:
1. Remove or avoid the allergen if known
2. Check if person has an EpiPen and help them use it
3. Call 911 immediately for severe reactions

STEP-BY-STEP:
1. Keep person calm and sitting upright
2. Loosen tight clothing
3. Do not give anything by mouth if swallowing is difficult
4. Monitor breathing and pulse

CALL 911 IF:
- Difficulty breathing or wheezing
- Swelling of face, lips, or throat
- Rapid pulse or dizziness
- Widespread rash or hives
- Vomiting or severe nausea
""",
            "Choking": """
IMMEDIATE ACTIONS:
1. Encourage coughing if person can still cough
2. Call 911 if person cannot cough, speak, or breathe

STEP-BY-STEP (Heimlich Maneuver):
1. Stand behind the person
2. Place arms around waist
3. Make a fist with one hand, place above navel
4. Grasp fist with other hand
5. Give quick upward thrusts
6. Continue until object is expelled or person becomes unconscious

CALL 911 IMMEDIATELY if person becomes unconscious
"""
        }
        
        return fallback_advice.get(emergency_type, """
GENERAL EMERGENCY ADVICE:
1. Stay calm and assess the situation
2. Call 911 if the situation is life-threatening
3. Do not move the person unless they are in immediate danger
4. Monitor breathing and consciousness
5. Provide comfort and reassurance
6. Wait for professional medical help
""")


class YouTubeService:
    """Service for finding relevant first aid videos"""
    
    def __init__(self):
        self.api_key = YOUTUBE_API_KEY
        self.base_url = "https://www.googleapis.com/youtube/v3"
    
    def search_first_aid_videos(self, emergency_type: str, max_results: int = 3) -> List[Dict]:
        """Search for first aid videos on YouTube"""
        if not self.api_key:
            return self._get_curated_videos(emergency_type)
        
        try:
            search_query = f"first aid {emergency_type} emergency"
            params = {
                "part": "snippet",
                "q": search_query,
                "type": "video",
                "maxResults": max_results,
                "key": self.api_key,
                "order": "relevance",
                "videoDuration": "short"
            }
            
            response = requests.get(f"{self.base_url}/search", params=params)
            
            if response.status_code == 200:
                data = response.json()
                videos = []
                for item in data.get('items', []):
                    videos.append({
                        "title": item['snippet']['title'],
                        "url": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                        "thumbnail": item['snippet']['thumbnails']['medium']['url'],
                        "description": item['snippet']['description'][:200] + "..."
                    })
                return videos
            else:
                return self._get_curated_videos(emergency_type)
                
        except Exception:
            return self._get_curated_videos(emergency_type)
    
    def _get_curated_videos(self, emergency_type: str) -> List[Dict]:
        """Return curated video links when API is not available"""
        curated_videos = {
            "Allergic Reactions": [
                {
                    "title": "How to Treat Severe Allergic Reactions",
                    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "description": "Learn how to recognize and treat severe allergic reactions including anaphylaxis."
                }
            ],
            "Choking": [
                {
                    "title": "Heimlich Maneuver - How to Help a Choking Person",
                    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", 
                    "description": "Step-by-step guide to performing the Heimlich maneuver."
                }
            ],
            "CPR": [
                {
                    "title": "How to Perform CPR - Adult",
                    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "description": "Learn proper CPR technique for adults."
                }
            ]
        }
        
        return curated_videos.get(emergency_type, [
            {
                "title": "Basic First Aid Techniques",
                "url": "https://www.youtube.com/results?search_query=first+aid+emergency",
                "description": "Search for first aid videos on YouTube"
            }
        ])


class MedicalDataService:
    """Service for retrieving patient medical data"""

    @staticmethod
    def get_student_medical_info(student_id: int) -> Dict:
        """Get comprehensive medical information for a student"""
        try:
            # Import Flask current_app to ensure we're in the right context
            from flask import current_app

            # Ensure we're in a Flask app context
            if not current_app:
                return {"error": "No Flask application context"}

            # Import models within the app context
            from app import Student, HealthRecord, EmergencyContact

            print(f"DEBUG: Getting medical info for student {student_id}")

            student = Student.query.get(student_id)
            if not student:
                print(f"DEBUG: Student {student_id} not found")
                return {"error": "Student not found"}

            print(f"DEBUG: Found student: {student.name}")

            # Get latest health record
            latest_record = HealthRecord.query.filter_by(
                student_id=student_id
            ).order_by(HealthRecord.record_date.desc()).first()

            print(f"DEBUG: Found {1 if latest_record else 0} health records")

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
                print(f"DEBUG: Processing health record from {latest_record.record_date}")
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
            print(f"DEBUG: Found {len(contacts)} emergency contacts")

            for contact in contacts:
                medical_info["emergency_contacts"].append({
                    "name": contact.name,
                    "relationship": contact.relationship,
                    "phone": contact.phone,
                    "is_primary": contact.is_primary,
                    "medical_authority": contact.medical_authority
                })

            print(f"DEBUG: Medical info compiled successfully for {student.name}")
            return medical_info

        except Exception as e:
            print(f"DEBUG: Error in get_student_medical_info: {str(e)}")
            return {"error": str(e)}
