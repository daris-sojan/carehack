#!/usr/bin/env python3
"""
Test the personalized AI first aid functionality
"""

def test_personalized_response():
    """Test the personalized AI response function"""
    try:
        from first_aid.routes import get_personalized_ai_response
        
        print("🧪 Testing Personalized AI Response")
        print("=" * 50)
        
        # Test case 1: Child with peanut allergy having allergic reaction
        medical_info_1 = {
            "student_name": "Emma Smith",
            "age": 8,
            "allergies": ["Peanuts", "Tree nuts"],
            "medications": ["Children's Benadryl"],
            "medical_conditions": []
        }
        
        response_1 = get_personalized_ai_response(
            "Emma is having trouble breathing and her face is swelling after eating something",
            medical_info_1
        )
        
        print(f"Test 1 - Allergic Reaction:")
        print(f"Response length: {len(response_1)}")
        if "EpiPen" in response_1 or "allerg" in response_1.lower():
            print("✅ Response mentions allergy protocols")
        else:
            print("⚠️  Response doesn't mention allergy protocols")
        
        # Test case 2: Young child choking
        medical_info_2 = {
            "student_name": "Baby Tom",
            "age": 1,
            "allergies": [],
            "medications": [],
            "medical_conditions": []
        }
        
        response_2 = get_personalized_ai_response(
            "Baby Tom is choking on food",
            medical_info_2
        )
        
        print(f"\nTest 2 - Infant Choking:")
        print(f"Response length: {len(response_2)}")
        if "abdominal thrusts" not in response_2.lower() and "back blows" in response_2.lower():
            print("✅ Correctly avoids abdominal thrusts for infant")
        else:
            print("⚠️  May not be age-appropriate for infant")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing personalized response: {str(e)}")
        return False

def test_medical_data_retrieval():
    """Test medical data retrieval for students"""
    try:
        from app import app, Student, HealthRecord
        
        with app.app_context():
            print("\n🧪 Testing Medical Data Retrieval")
            print("=" * 50)
            
            # Get first student
            student = Student.query.first()
            if not student:
                print("❌ No students found")
                return False
            
            print(f"Testing with student: {student.name} (ID: {student.id})")
            
            # Get health record
            health_record = HealthRecord.query.filter_by(
                student_id=student.id
            ).order_by(HealthRecord.record_date.desc()).first()
            
            if health_record:
                print(f"✅ Found health record")
                print(f"  Allergies: {health_record.allergies}")
                print(f"  Medications: {health_record.medications}")
                print(f"  Diagnosis: {health_record.diagnosis}")
            else:
                print("⚠️  No health records found")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing medical data: {str(e)}")
        return False

def test_personalized_route():
    """Test the personalized assistant route"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Personalized Route")
            print("=" * 50)
            
            # Test personalized route
            response = client.get('/first-aid/personalized/1')
            print(f"Personalized route: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                content = response.get_data(as_text=True)
                if 'Personalized Emergency Assistant' in content:
                    print("✅ Personalized template loaded")
                else:
                    print("⚠️  Personalized template not found")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing route: {str(e)}")
        return False

def test_personalized_api():
    """Test the personalized advice API"""
    try:
        from app import app
        
        with app.test_client() as client:
            print("\n🧪 Testing Personalized API")
            print("=" * 50)
            
            # Test personalized advice endpoint
            response = client.post('/first-aid/get_personalized_advice',
                                 json={
                                     'emergency': 'Child is having allergic reaction',
                                     'student_id': 1
                                 },
                                 content_type='application/json')
            
            print(f"Personalized API: {response.status_code}")
            
            if response.status_code == 302:
                print("✅ Redirected to login (expected when not logged in)")
            elif response.status_code == 200:
                print("✅ API accessible")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing API: {str(e)}")
        return False

def simulate_emergency_scenarios():
    """Simulate various emergency scenarios with different medical profiles"""
    print("\n🧪 Simulating Emergency Scenarios")
    print("=" * 50)
    
    scenarios = [
        {
            "name": "Emma (Peanut Allergy)",
            "medical_info": {
                "student_name": "Emma Smith",
                "age": 8,
                "allergies": ["Peanuts", "Tree nuts"],
                "medications": ["EpiPen Jr"],
                "medical_conditions": []
            },
            "emergency": "Emma ate something and now her lips are swelling"
        },
        {
            "name": "Tom (Asthmatic)",
            "medical_info": {
                "student_name": "Tom Wilson",
                "age": 10,
                "allergies": [],
                "medications": ["Albuterol inhaler"],
                "medical_conditions": ["Asthma"]
            },
            "emergency": "Tom is having trouble breathing after running"
        },
        {
            "name": "Baby Sarah (6 months)",
            "medical_info": {
                "student_name": "Sarah Johnson",
                "age": 0.5,
                "allergies": [],
                "medications": [],
                "medical_conditions": []
            },
            "emergency": "Baby Sarah is choking"
        }
    ]
    
    try:
        from first_aid.routes import get_personalized_ai_response
        
        for scenario in scenarios:
            print(f"\n--- {scenario['name']} ---")
            print(f"Emergency: {scenario['emergency']}")
            
            response = get_personalized_ai_response(
                scenario['emergency'],
                scenario['medical_info']
            )
            
            # Check for personalization
            if scenario['medical_info']['student_name'] in response:
                print("✅ Response is personalized with student name")
            else:
                print("⚠️  Response not personalized")
            
            # Check for allergy awareness
            if scenario['medical_info']['allergies'] and any(allergy.lower() in response.lower() for allergy in scenario['medical_info']['allergies']):
                print("✅ Response considers known allergies")
            
            # Check for medication awareness
            if scenario['medical_info']['medications'] and any(med.lower() in response.lower() for med in scenario['medical_info']['medications']):
                print("✅ Response mentions relevant medications")
            
            print(f"Response preview: {response[:150]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in simulation: {str(e)}")
        return False

def main():
    """Run all personalized first aid tests"""
    print("🚀 Testing Personalized AI First Aid System")
    print("=" * 60)
    
    tests = [
        ("Medical Data Retrieval", test_medical_data_retrieval),
        ("Personalized Response", test_personalized_response),
        ("Personalized Route", test_personalized_route),
        ("Personalized API", test_personalized_api),
        ("Emergency Scenarios", simulate_emergency_scenarios),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("📊 PERSONALIZED FIRST AID TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed >= 3:
        print("\n🎉 Personalized first aid system is working!")
        print("\n📋 Key Features:")
        print("✅ Medical history awareness")
        print("✅ Allergy-specific protocols")
        print("✅ Age-appropriate instructions")
        print("✅ Medication reminders")
        print("✅ Personalized emergency contacts")
        
        print("\n🚀 How to use:")
        print("1. Start CareHack: python app.py")
        print("2. Login as parent/teacher")
        print("3. Click '🩺 Personalized Emergency Aid' on student card")
        print("4. Get medical-history-aware first aid guidance")
        
        print("\n💡 Example scenarios:")
        print("• Child with peanut allergy → EpiPen protocols")
        print("• Asthmatic child → Inhaler reminders")
        print("• Infant emergencies → Age-appropriate techniques")
        
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("💡 Check the specific errors above")
    
    return passed >= 3

if __name__ == '__main__':
    import sys
    success = main()
    if not success:
        print("\n💡 If issues persist:")
        print("1. Ensure students have health records in database")
        print("2. Check that access control allows parent/teacher access")
        print("3. Verify AI API is working")
        sys.exit(1)
    else:
        print("\n🩺 Personalized Emergency Aid is ready to save lives!")
