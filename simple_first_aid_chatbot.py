#!/usr/bin/env python3
"""
Simple First Aid Chatbot - Just works!
"""

from flask import Flask, render_template, request, jsonify
import requests
import json

app = Flask(__name__)

# Simple HTML template as a string
CHATBOT_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>First Aid Chatbot</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .chat-container {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            color: #d32f2f;
            margin-bottom: 30px;
        }
        .chat-box {
            height: 400px;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            overflow-y: auto;
            background-color: #fafafa;
            margin-bottom: 20px;
        }
        .message {
            margin-bottom: 15px;
            padding: 10px;
            border-radius: 8px;
        }
        .user-message {
            background-color: #e3f2fd;
            text-align: right;
        }
        .bot-message {
            background-color: #fff3e0;
        }
        .input-container {
            display: flex;
            gap: 10px;
        }
        .input-field {
            flex: 1;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        .send-button {
            padding: 12px 20px;
            background-color: #d32f2f;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        .send-button:hover {
            background-color: #b71c1c;
        }
        .send-button:disabled {
            background-color: #ccc;
            cursor: not-allowed;
        }
        .emergency-warning {
            background-color: #ffebee;
            border: 2px solid #f44336;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        .loading {
            color: #666;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="header">
            <h1>🚨 AI First Aid Chatbot</h1>
            <p>Get immediate first aid guidance powered by AI</p>
            <div style="background: #e8f5e8; padding: 10px; border-radius: 5px; margin: 10px 0;">
                <small>🤖 <strong>AI-Powered:</strong> Advanced responses with fallback to expert knowledge</small>
            </div>
        </div>
        
        <div class="emergency-warning">
            <strong>⚠️ EMERGENCY WARNING:</strong> If this is a life-threatening emergency, call 911 immediately!
        </div>
        
        <div id="chatBox" class="chat-box">
            <div class="message bot-message">
                <strong>First Aid Assistant:</strong> Hello! I'm here to help with first aid guidance. 
                Describe the emergency situation and I'll provide step-by-step instructions.
                <br><br>
                <em>Examples:</em>
                <ul>
                    <li>"Someone is choking"</li>
                    <li>"Child has a nosebleed"</li>
                    <li>"Person fell and hurt their ankle"</li>
                    <li>"Someone got burned"</li>
                </ul>
            </div>
        </div>
        
        <div class="input-container">
            <input type="text" id="userInput" class="input-field" 
                   placeholder="Describe the emergency situation..." 
                   onkeypress="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()" id="sendBtn" class="send-button">Send</button>
        </div>
    </div>

    <script>
        function addMessage(message, isUser = false) {
            const chatBox = document.getElementById('chatBox');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            messageDiv.innerHTML = `<strong>${isUser ? 'You' : 'First Aid Assistant'}:</strong> ${message}`;
            chatBox.appendChild(messageDiv);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        function sendMessage() {
            const input = document.getElementById('userInput');
            const sendBtn = document.getElementById('sendBtn');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            addMessage(message, true);
            
            // Clear input and disable button
            input.value = '';
            sendBtn.disabled = true;
            sendBtn.textContent = 'Thinking...';
            
            // Add loading message
            addMessage('<span class="loading">🤖 AI is analyzing the emergency and preparing first aid guidance...</span>');
            
            // Send to backend
            fetch('/get_first_aid_advice', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ emergency: message })
            })
            .then(response => response.json())
            .then(data => {
                // Remove loading message
                const chatBox = document.getElementById('chatBox');
                chatBox.removeChild(chatBox.lastChild);
                
                if (data.success) {
                    addMessage(data.advice);
                } else {
                    addMessage('Sorry, I encountered an error. Please try again or call emergency services if this is urgent.');
                }
            })
            .catch(error => {
                // Remove loading message
                const chatBox = document.getElementById('chatBox');
                chatBox.removeChild(chatBox.lastChild);
                addMessage('Sorry, I encountered an error. Please try again or call emergency services if this is urgent.');
            })
            .finally(() => {
                sendBtn.disabled = false;
                sendBtn.textContent = 'Send';
                input.focus();
            });
        }

        // Focus on input when page loads
        document.getElementById('userInput').focus();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Simple chatbot interface"""
    return CHATBOT_HTML

@app.route('/get_first_aid_advice', methods=['POST'])
def get_first_aid_advice():
    """Get first aid advice from AI"""
    try:
        data = request.get_json()
        emergency = data.get('emergency', '')
        
        if not emergency:
            return jsonify({
                'success': False,
                'error': 'No emergency description provided'
            })
        
        # Create enhanced first aid prompt
        prompt = f"""EMERGENCY SITUATION: {emergency}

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

        # Try to get AI response (you can replace this with any AI service)
        advice = get_ai_response(prompt)
        
        return jsonify({
            'success': True,
            'advice': advice
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

def get_ai_response(prompt):
    """Get AI response using OpenRouter API with multiple model fallbacks"""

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
                    "HTTP-Referer": "http://localhost:5000",
                    "X-Title": "First Aid Chatbot"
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
    
    # Option 2: Fallback to basic first aid responses
    emergency_lower = prompt.lower()
    
    if 'chok' in emergency_lower:
        return """🚨 CHOKING EMERGENCY:

1. **If person can cough/speak:** Encourage coughing
2. **If person cannot breathe:**
   - Stand behind them
   - Give 5 back blows between shoulder blades
   - Give 5 abdominal thrusts (Heimlich maneuver)
   - Repeat until object comes out

3. **Call 911 immediately if:**
   - Person becomes unconscious
   - Object doesn't come out
   - Person turns blue

**For infants under 1 year:** Use back blows and chest thrusts, NOT abdominal thrusts."""

    elif 'bleed' in emergency_lower or 'cut' in emergency_lower:
        return """🩸 BLEEDING EMERGENCY:

1. **Apply direct pressure:**
   - Use clean cloth/gauze
   - Press firmly on wound
   - Don't remove cloth if soaked - add more on top

2. **Elevate the injured area** above heart level if possible

3. **Call 911 if:**
   - Bleeding won't stop after 10 minutes
   - Blood is spurting
   - Wound is deep or large
   - Person shows signs of shock

4. **For severe bleeding:** Apply pressure to pressure points between wound and heart"""

    elif 'burn' in emergency_lower:
        return """🔥 BURN EMERGENCY:

1. **Cool the burn:**
   - Run cool (not cold) water over burn for 10-20 minutes
   - Remove from heat source immediately

2. **Do NOT:**
   - Use ice
   - Apply butter or oils
   - Break blisters

3. **Call 911 if:**
   - Burn is larger than palm of hand
   - Burn is on face, hands, feet, or genitals
   - Burn looks white or charred
   - Person is in severe pain

4. **Cover with clean, dry cloth** after cooling"""

    elif 'fall' in emergency_lower or 'ankle' in emergency_lower or 'sprain' in emergency_lower:
        return """🦴 INJURY FROM FALL:

1. **Don't move person if:**
   - They hit their head
   - Neck or back pain
   - Can't move limbs

2. **For sprains/strains (R.I.C.E.):**
   - **Rest:** Don't use injured area
   - **Ice:** 15-20 minutes every 2-3 hours
   - **Compression:** Wrap with elastic bandage
   - **Elevation:** Raise above heart level

3. **Call 911 if:**
   - Bone is visible
   - Limb is deformed
   - Person can't bear weight
   - Severe pain or numbness

4. **Check for head injury signs:** Confusion, vomiting, severe headache"""

    elif 'nose' in emergency_lower and 'bleed' in emergency_lower:
        return """👃 NOSEBLEED:

1. **Sit upright and lean forward**
2. **Pinch soft part of nose** for 10-15 minutes
3. **Breathe through mouth**
4. **Apply ice pack** to bridge of nose

**Do NOT:**
- Tilt head back
- Lie down
- Pack nose with tissues

**Call 911 if:**
- Bleeding won't stop after 20 minutes
- Bleeding is heavy
- Person has trouble breathing
- Nosebleed after head injury"""

    else:
        return f"""🚨 GENERAL FIRST AID GUIDANCE:

For the situation you described: "{emergency_lower}"

**Immediate steps:**
1. Ensure scene is safe
2. Check if person is responsive
3. Call 911 if situation is serious

**Basic first aid principles:**
- Stay calm
- Don't move injured person unless in immediate danger
- Apply direct pressure to bleeding
- Keep person warm and comfortable
- Monitor breathing and consciousness

**Call 911 immediately if:**
- Person is unconscious
- Difficulty breathing
- Severe bleeding
- Signs of shock
- Any life-threatening emergency

**This is general guidance. For specific medical emergencies, always call 911 first.**"""

if __name__ == '__main__':
    print("🚀 Starting Simple First Aid Chatbot...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("💬 Just type your emergency and get first aid advice!")
    app.run(debug=True, port=5000)
