"""
Configuration for First Aid Chatbot
"""

# OpenRouter API Configuration
OPENROUTER_API_KEY = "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"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = "anthropic/claude-3.5-sonnet"

# YouTube API Configuration (optional - for video search)
YOUTUBE_API_KEY = None  # Add your YouTube API key here if you want video integration

# First Aid Categories
FIRST_AID_CATEGORIES = [
    "Allergic Reactions",
    "Breathing Problems", 
    "Cuts and Wounds",
    "Burns",
    "Choking",
    "Fever",
    "Seizures",
    "Poisoning",
    "Sprains and Fractures",
    "Unconsciousness",
    "Heart Problems",
    "Other Emergency"
]

# Emergency Contact Numbers
EMERGENCY_CONTACTS = {
    "Emergency Services": "911",
    "Poison Control": "1-800-222-1222",
    "Crisis Hotline": "988"
}
