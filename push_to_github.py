#!/usr/bin/env python3
"""
Push CareHack code to GitHub repository
"""

import subprocess
import os

def run_command(command, description):
    """Run a command and return success status"""
    try:
        print(f"🔄 {description}...")
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print(f"✅ {description} successful!")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ {description} failed!")
            if result.stderr.strip():
                print(f"   Error: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {str(e)}")
        return False

def check_git_status():
    """Check current git status"""
    try:
        print("🔍 Checking Git Status")
        print("=" * 40)
        
        # Check if we're in a git repository
        result = subprocess.run("git status", shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Git repository detected")
            print(f"Status:\n{result.stdout}")
            return True
        else:
            print("❌ Not a git repository or git not available")
            return False
    except Exception as e:
        print(f"❌ Error checking git status: {str(e)}")
        return False

def setup_git_repo():
    """Setup git repository if needed"""
    print("\n🔧 Setting up Git Repository")
    print("=" * 40)
    
    commands = [
        ("git init", "Initialize git repository"),
        ("git remote add origin https://github.com/daris-sojan/carehack.git", "Add remote origin"),
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            # If remote already exists, that's okay
            if "remote add origin" in command:
                print("   (Remote origin might already exist - continuing)")
                continue
            else:
                return False
    
    return True

def add_and_commit_changes():
    """Add and commit all changes"""
    print("\n📝 Adding and Committing Changes")
    print("=" * 40)
    
    commands = [
        ("git add .", "Add all files"),
        ('git commit -m "🩺 Complete AI-powered personalized emergency first aid system\n\n✅ Features:\n- AI chatbot with OpenRouter integration\n- Personalized medical history awareness\n- Neon PostgreSQL database integration\n- Real-time emergency guidance\n- Teacher and parent dashboards\n- Student medical profiles\n- Emergency contact management\n\n🔧 Technical improvements:\n- Fixed SQLAlchemy context issues\n- Robust error handling\n- Fallback mechanisms\n- Clean code architecture"', "Commit changes"),
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            if "nothing to commit" in command:
                print("   (No changes to commit - continuing)")
                continue
            else:
                return False
    
    return True

def push_to_github():
    """Push code to GitHub"""
    print("\n🚀 Pushing to GitHub")
    print("=" * 40)
    
    commands = [
        ("git branch -M main", "Set main branch"),
        ("git push -u origin main", "Push to GitHub"),
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    
    return True

def create_readme():
    """Create or update README.md"""
    readme_content = """# 🩺 CareHack - AI-Powered Emergency First Aid System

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
"""
    
    try:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(readme_content)
        print("✅ README.md created/updated")
        return True
    except Exception as e:
        print(f"❌ Error creating README: {str(e)}")
        return False

def main():
    """Main function to push code to GitHub"""
    print("🚀 CareHack - Push to GitHub")
    print("=" * 60)
    
    # Check current directory
    current_dir = os.getcwd()
    print(f"📁 Current directory: {current_dir}")
    
    # Create README
    create_readme()
    
    # Check git status
    if not check_git_status():
        if not setup_git_repo():
            print("❌ Failed to setup git repository")
            return False
    
    # Add and commit changes
    if not add_and_commit_changes():
        print("❌ Failed to commit changes")
        return False
    
    # Push to GitHub
    if not push_to_github():
        print("❌ Failed to push to GitHub")
        return False
    
    print("\n🎉 Successfully pushed to GitHub!")
    print("🔗 Repository: https://github.com/daris-sojan/carehack.git")
    print("\n✅ Your CareHack AI Emergency First Aid system is now on GitHub!")
    
    return True

if __name__ == '__main__':
    success = main()
    if success:
        print("\n🌟 CareHack is ready to save lives! 🩺")
    else:
        print("\n💡 If you encounter issues:")
        print("1. Make sure you have git installed")
        print("2. Check your GitHub credentials")
        print("3. Ensure you have write access to the repository")
