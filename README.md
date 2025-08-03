# 🩺 CareHack - AI-Powered Emergency First Aid System

An intelligent healthcare management system with personalized emergency first aid assistance powered by AI.

## ✨ Features

### 🤖 AI-Powered Emergency Assistant
- **Personalized Guidance**: AI responses based on individual medical history
- **Real-time Analysis**: Instant emergency situation assessment
- **Medical History Awareness**: Considers allergies, medications, and conditions
- **Age-Appropriate Instructions**: Tailored guidance for different age groups

### 👥 Multi-User Dashboard
- **Parent Dashboard**: Manage children's health records and emergency access
- **Teacher Dashboard**: Access student emergency information during school hours
- **Doctor Dashboard**: Comprehensive patient management and medical records

### 🏥 Medical Data Management
- **Health Records**: Complete medical history tracking
- **Allergy Management**: Critical allergy information for emergencies
- **Medication Tracking**: Current medications and emergency protocols
- **Emergency Contacts**: Quick access to guardians and medical authorities

### 🔧 Technical Features
- **Neon PostgreSQL**: Cloud database for reliable data storage
- **OpenRouter AI**: Advanced language models for emergency guidance
- **Flask Backend**: Robust Python web framework
- **Responsive Design**: Works on all devices
- **Real-time Updates**: Live emergency notifications

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL (Neon)
- OpenRouter API key

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/daris-sojan/carehack.git
   cd carehack
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   # Database
   export DATABASE_URL="your_neon_postgresql_url"
   
   # AI Integration
   export OPENROUTER_API_KEY="your_openrouter_api_key"
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   ```
   http://localhost:5000
   ```

## 👤 Demo Accounts

### Teacher Login
- **Username**: `sarah.johnson@school1.edu`
- **Password**: `password123`

### Parent Login
- **Username**: `john_smith`
- **Password**: `password123`

## 🩺 Emergency First Aid Usage

### For Teachers
1. Login to teacher dashboard
2. Find student needing help
3. Click "🩺 Personalized Emergency Aid"
4. Describe the emergency situation
5. Receive AI-powered, personalized guidance

### For Parents
1. Login to parent dashboard
2. Select your child
3. Access emergency first aid assistant
4. Get immediate, tailored medical guidance

## 💬 Example Emergency Scenarios

### Allergic Reaction
**Input**: "Emma ate something and her lips are swelling"

**AI Response**:
```
🚨 ALLERGIC REACTION EMERGENCY - Emma Smith:
- CALL 911 IMMEDIATELY - Emma has known allergies to: Peanuts, Tree nuts
- Look for EpiPen or emergency medications
- Use EpiPen immediately on outer thigh
- Known allergies: Peanuts, Tree nuts
```

### Breathing Difficulty
**Input**: "Tom is having trouble breathing after running"

**AI Response**:
```
🚨 BREATHING EMERGENCY - Tom Wilson (10 years old):
- Check for Tom's albuterol inhaler immediately
- Help Tom use inhaler: 2 puffs, wait 1 minute
- Known condition: Asthma
- Medications: Albuterol inhaler available
```

## 🏗️ Architecture

```
CareHack/
├── app.py                 # Main Flask application
├── first_aid/            # Emergency first aid module
│   ├── routes.py         # AI chatbot routes
│   ├── services.py       # AI integration services
│   └── templates/        # Emergency aid templates
├── templates/            # Main application templates
├── static/              # CSS, JS, images
└── requirements.txt     # Python dependencies
```

## 🔧 Key Technologies

- **Backend**: Flask, SQLAlchemy, PostgreSQL
- **AI Integration**: OpenRouter API, Multiple LLM models
- **Database**: Neon PostgreSQL (cloud)
- **Frontend**: HTML5, Bootstrap, JavaScript
- **Authentication**: Flask-Login
- **Real-time**: Server-sent events

## 🛡️ Security Features

- **Access Control**: Role-based permissions
- **Data Encryption**: Secure medical data handling
- **Authentication**: Secure login system
- **Privacy**: HIPAA-compliant data practices

## 🌟 AI Models Supported

- Google Gemma 2 9B
- Microsoft Phi-3 Mini
- Meta Llama 3.2 3B
- Qwen 2 7B
- Automatic fallback system

## 📱 Mobile Support

- Responsive design for all devices
- Touch-friendly emergency interfaces
- Quick access emergency buttons
- Offline fallback capabilities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Emergency Disclaimer

This system provides first aid guidance but does not replace professional medical care. Always call emergency services (911) for life-threatening situations.

## 📞 Support

For technical support or questions:
- Create an issue on GitHub
- Contact: [your-email@example.com]

---

**🩺 CareHack - Saving lives through intelligent emergency care** 🚀
