"""
Configuration Example File
Copy this file to config.py and add your GEMINI_API_KEY
"""

# File upload settings
MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB in bytes
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
UPLOAD_FOLDER = 'uploads'

# Flask secret key (change this in production!)
SECRET_KEY = 'dev-secret-key-change-in-production'

# AI/Gemini API Configuration
# Get your API key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = 'your-api-key-here'
GEMINI_MODEL = 'gemini-2.5-flash'  # Fast and cost-effective model
