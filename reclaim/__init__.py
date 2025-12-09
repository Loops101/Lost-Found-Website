# reclaim/__init__.py
import google.generativeai as genai
from django.conf import settings

# This runs when Django starts — configures Gemini globally
genai.configure(api_key=settings.GEMINI_API_KEY)