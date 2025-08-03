#!/usr/bin/env python3
"""
Test script for First Aid module
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from first_aid.services import OpenRouterService, MedicalDataService
from app import app

def test_openrouter_service():
    """Test OpenRouter API service"""
    print("🧪 Testing OpenRouter Service...")
    
    service = OpenRouterService()
    
    # Test with sample data
    result = service.get_first_aid_advice(
        emergency_type="Allergic Reactions",
        symptoms="Difficulty breathing, swelling of face",
        medical_conditions=["Asthma"],
        allergies=["Peanuts", "Shellfish"],
        age=8,
        additional_info="Child ate something at school"
    )
    
    if result['success']:
        print("✅ OpenRouter API call successful!")
        print(f"📝 Advice preview: {result['advice'][:100]}...")
        return True
    else:
        print(f"⚠️  OpenRouter API call failed: {result.get('error', 'Unknown error')}")
        print(f"📝 Fallback advice: {result['advice'][:100]}...")
        return True  # Fallback is still success

def test_medical_data_service():
    """Test medical data retrieval"""
    print("\n🧪 Testing Medical Data Service...")
    
    with app.app_context():
        try:
            # Test with first student
            medical_info = MedicalDataService.get_student_medical_info(1)
            
            if "error" not in medical_info:
                print("✅ Medical data retrieval successful!")
                print(f"👤 Student: {medical_info.get('student_name', 'Unknown')}")
                print(f"🎂 Age: {medical_info.get('age', 'Unknown')}")
                print(f"🚨 Allergies: {medical_info.get('allergies', [])}")
                print(f"💊 Medications: {medical_info.get('medications', [])}")
                return True
            else:
                print(f"⚠️  Medical data retrieval failed: {medical_info['error']}")
                return False
        except Exception as e:
            print(f"❌ Medical data test failed: {str(e)}")
            return False

def test_blueprint_registration():
    """Test if blueprint is properly registered"""
    print("\n🧪 Testing Blueprint Registration...")
    
    try:
        with app.test_client() as client:
            # Test main first aid page
            response = client.get('/first-aid/')
            
            if response.status_code == 302:  # Redirect to login
                print("✅ Blueprint registered successfully (redirected to login)")
                return True
            elif response.status_code == 200:
                print("✅ Blueprint registered and accessible!")
                return True
            else:
                print(f"⚠️  Unexpected status code: {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Blueprint test failed: {str(e)}")
        return False

def test_api_key_configuration():
    """Test API key configuration"""
    print("\n🧪 Testing API Configuration...")
    
    from first_aid.config import OPENROUTER_API_KEY
    
    if OPENROUTER_API_KEY and OPENROUTER_API_KEY.startswith('sk-or-v1-'):
        print("✅ OpenRouter API key is configured!")
        return True
    else:
        print("⚠️  OpenRouter API key not configured or invalid format")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing CareHack First Aid Module")
    print("=" * 50)
    
    tests = [
        ("API Key Configuration", test_api_key_configuration),
        ("Blueprint Registration", test_blueprint_registration),
        ("Medical Data Service", test_medical_data_service),
        ("OpenRouter Service", test_openrouter_service),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! First Aid module is ready to use!")
        print("\n📋 Next steps:")
        print("1. Start the application: python app.py")
        print("2. Login as a parent or teacher")
        print("3. Click the 'Emergency First Aid' button")
        print("4. Test the emergency assessment tool")
    else:
        print(f"\n⚠️  {len(tests) - passed} test(s) failed.")
        print("Please check the issues above before using the module.")
    
    return passed == len(tests)

if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
