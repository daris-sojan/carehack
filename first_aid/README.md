# First Aid Chatbot Module

An intelligent first aid assistant integrated into the CareHack platform that provides personalized emergency guidance based on student medical information.

## Features

### 🚨 Emergency Assessment
- **Personalized Guidance**: Considers student's medical history, allergies, and current medications
- **AI-Powered Advice**: Uses OpenRouter API with Claude 3.5 Sonnet for intelligent first aid instructions
- **Age-Appropriate**: Tailors advice based on the student's age
- **Step-by-Step Instructions**: Clear, actionable guidance for emergency situations

### 📱 User Interface
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Emergency-Focused UI**: Red color scheme for urgency and clarity
- **Quick Access**: Integrated into parent and teacher dashboards
- **Real-time Results**: Instant AI-generated advice with loading indicators

### 🎥 Video Integration
- **YouTube Integration**: Finds relevant first aid demonstration videos
- **Curated Content**: Fallback to hand-picked educational videos
- **Visual Learning**: Complements text instructions with video demonstrations

### 📋 Medical Context
- **Allergy Awareness**: Considers known allergies in advice
- **Medication Interactions**: Accounts for current medications
- **Medical Conditions**: Factors in existing health conditions
- **Emergency Contacts**: Quick access to authorized emergency contacts

## File Structure

```
first_aid/
├── __init__.py                 # Module initialization
├── config.py                   # Configuration settings
├── services.py                 # Core services (AI, YouTube, Medical Data)
├── routes.py                   # Flask routes and endpoints
├── README.md                   # This documentation
└── templates/first_aid/        # HTML templates
    ├── base.html              # Base template with emergency styling
    ├── index.html             # Main first aid page
    ├── emergency_form.html     # Emergency assessment form
    ├── quick_reference.html    # Quick reference guide
    └── error.html             # Error pages
```

## Services

### OpenRouterService
- **Purpose**: Interfaces with OpenRouter API for AI-generated first aid advice
- **Model**: Uses Claude 3.5 Sonnet for high-quality medical guidance
- **Fallback**: Provides basic first aid advice if API fails
- **Safety**: Emphasizes when to call emergency services

### YouTubeService
- **Purpose**: Finds relevant first aid demonstration videos
- **Search**: Searches YouTube for emergency-specific content
- **Curated**: Falls back to hand-picked educational videos
- **Filtering**: Prioritizes short, relevant instructional content

### MedicalDataService
- **Purpose**: Retrieves student medical information from the database
- **Data Sources**: Health records, allergies, medications, emergency contacts
- **Privacy**: Respects user access permissions
- **Integration**: Seamlessly connects with existing CareHack data

## Configuration

### API Keys
```python
# OpenRouter API (Required)
OPENROUTER_API_KEY = "sk-or-v1-..."

# YouTube API (Optional)
YOUTUBE_API_KEY = "your-youtube-api-key"
```

### Emergency Categories
- Allergic Reactions
- Breathing Problems
- Cuts and Wounds
- Burns
- Choking
- Fever
- Seizures
- Poisoning
- Sprains and Fractures
- Unconsciousness
- Heart Problems
- Other Emergency

## Usage

### For Parents
1. Login to CareHack parent dashboard
2. Click "Emergency First Aid" button
3. Select the child who needs help
4. Describe the emergency situation
5. Receive personalized first aid instructions

### For Teachers
1. Login to CareHack teacher dashboard
2. Click "Emergency First Aid" button
3. Select the student who needs help
4. Describe the emergency situation
5. Get guidance considering the student's medical history

### API Endpoints

#### GET `/first-aid/`
Main first aid assistant page

#### GET `/first-aid/emergency/<student_id>`
Emergency assessment form for specific student

#### POST `/first-aid/get-advice`
Get AI-generated first aid advice
```json
{
  "student_id": 1,
  "emergency_type": "Allergic Reactions",
  "symptoms": "Difficulty breathing, swelling",
  "additional_info": "Ate something at school"
}
```

#### GET `/first-aid/quick-reference`
Quick reference guide for common emergencies

#### GET `/first-aid/api/medical-info/<student_id>`
Get student medical information (JSON API)

## Safety Features

### Medical Context Integration
- ✅ Considers known allergies
- ✅ Accounts for current medications
- ✅ Factors in medical conditions
- ✅ Age-appropriate guidance

### Emergency Protocols
- ✅ Emphasizes when to call 911
- ✅ Provides emergency contact access
- ✅ Clear step-by-step instructions
- ✅ Professional medical disclaimer

### Access Control
- ✅ Role-based permissions
- ✅ Student access verification
- ✅ Secure data handling
- ✅ Privacy protection

## Installation

1. **Install Dependencies**:
   ```bash
   pip install requests
   ```

2. **Configure API Key**:
   Update `first_aid/config.py` with your OpenRouter API key

3. **Register Blueprint**:
   The blueprint is automatically registered in `app.py`

4. **Test Installation**:
   ```bash
   python test_first_aid.py
   ```

## Testing

Run the test suite to verify everything works:

```bash
python test_first_aid.py
```

Tests include:
- ✅ API key configuration
- ✅ Blueprint registration
- ✅ Medical data retrieval
- ✅ OpenRouter service functionality

## Security Considerations

- **API Key Security**: Store API keys securely, never commit to version control
- **Medical Data**: Handle medical information with appropriate privacy measures
- **Access Control**: Verify user permissions before providing medical data
- **Disclaimers**: Always emphasize that this tool doesn't replace professional medical care

## Future Enhancements

- 🔄 Real-time chat interface
- 📱 Mobile app integration
- 🌍 Multi-language support
- 📊 Emergency response analytics
- 🔗 Integration with local emergency services
- 🎯 Machine learning for improved advice
- 📞 Direct emergency service calling
- 📋 Incident reporting and documentation

## Support

For issues or questions about the First Aid module:
1. Check the test results: `python test_first_aid.py`
2. Verify API key configuration
3. Check Flask application logs
4. Ensure database connectivity

## License

This module is part of the CareHack platform and follows the same licensing terms.
