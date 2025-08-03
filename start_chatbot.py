#!/usr/bin/env python3
"""
Easy startup script for the AI First Aid Chatbot
"""

import subprocess
import sys
import time
import webbrowser
from threading import Timer

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import requests
        import flask
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("💡 Install with: pip install flask requests")
        return False

def open_browser():
    """Open browser after a delay"""
    time.sleep(2)  # Wait for server to start
    try:
        webbrowser.open('http://localhost:5000')
        print("🌐 Browser opened automatically")
    except:
        print("💡 Manually open: http://localhost:5000")

def main():
    """Start the chatbot with helpful messages"""
    print("🚀 Starting AI First Aid Chatbot")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        return False
    
    print("🤖 Features:")
    print("  ✅ AI-powered responses")
    print("  ✅ Multiple model fallbacks")
    print("  ✅ Built-in expert knowledge")
    print("  ✅ Emergency guidance")
    
    print("\n📱 Usage:")
    print("  • Type emergency situations")
    print("  • Get step-by-step first aid")
    print("  • AI analyzes and responds")
    print("  • Always emphasizes 911 when needed")
    
    print("\n🧪 Try these examples:")
    print("  'Someone is choking on food'")
    print("  'Child fell and scraped knee'")
    print("  'Person burned hand on stove'")
    print("  'Someone having allergic reaction'")
    
    print("\n🌐 Opening browser in 2 seconds...")
    
    # Open browser automatically
    Timer(2.0, open_browser).start()
    
    # Start the chatbot
    try:
        print("\n🚀 Starting server...")
        subprocess.run([sys.executable, "simple_first_aid_chatbot.py"])
    except KeyboardInterrupt:
        print("\n👋 Chatbot stopped. Thanks for using First Aid Assistant!")
    except Exception as e:
        print(f"\n❌ Error starting chatbot: {e}")
        return False
    
    return True

if __name__ == '__main__':
    success = main()
    if not success:
        print("\n💡 If issues persist:")
        print("1. Run directly: python simple_first_aid_chatbot.py")
        print("2. Check dependencies: pip install flask requests")
        print("3. Open manually: http://localhost:5000")
        input("\nPress Enter to exit...")
