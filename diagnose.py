#!/usr/bin/env python
"""
ReClaim AI Diagnostic Script
Run this to find out why AI analysis isn't working
"""

import sys
import os

def print_header(text):
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)

def check_with_status(description, success, details=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"\n{description}")
    print(f"Status: {status}")
    if details:
        print(f"Details: {details}")
    return success

def main():
    print_header("ReClaim AI Diagnostic Tool")
    print("This will help identify why image analysis isn't working\n")
    
    all_checks_passed = True
    
    # Check 1: Python Version
    print_header("Check 1: Python Version")
    python_version = sys.version_info
    version_ok = python_version.major == 3 and python_version.minor >= 8
    all_checks_passed &= check_with_status(
        "Checking Python version (need 3.8+)",
        version_ok,
        f"You have Python {python_version.major}.{python_version.minor}"
    )
    
    # Check 2: Django
    print_header("Check 2: Django Installation")
    try:
        import django
        django_ok = True
        django_version = django.__version__
        details = f"Django {django_version} installed"
    except ImportError:
        django_ok = False
        details = "Django not found"
    
    all_checks_passed &= check_with_status(
        "Checking Django installation",
        django_ok,
        details
    )
    
    # Check 3: Google Generative AI
    print_header("Check 3: Google Generative AI Package")
    try:
        import google.generativeai as genai
        genai_ok = True
        details = "google-generativeai package installed"
    except ImportError:
        genai_ok = False
        details = "❌ NOT INSTALLED - Run: pip install google-generativeai"
    
    all_checks_passed &= check_with_status(
        "Checking google-generativeai package",
        genai_ok,
        details
    )
    
    # Check 4: Pillow
    print_header("Check 4: Pillow (PIL) Package")
    try:
        from PIL import Image
        pillow_ok = True
        details = "Pillow installed"
    except ImportError:
        pillow_ok = False
        details = "❌ NOT INSTALLED - Run: pip install Pillow"
    
    all_checks_passed &= check_with_status(
        "Checking Pillow package",
        pillow_ok,
        details
    )
    
    # Check 5: Django Settings
    print_header("Check 5: Django Settings")
    try:
        # Set up Django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ReClaim.settings')
        
        # Try different common project names
        possible_projects = ['ReClaim', 'reclaim', 'config', 'core']
        settings_found = False
        
        for project_name in possible_projects:
            try:
                os.environ['DJANGO_SETTINGS_MODULE'] = f'{project_name}.settings'
                django.setup()
                from django.conf import settings
                settings_found = True
                break
            except:
                continue
        
        if settings_found:
            # Check for API key
            has_api_key = hasattr(settings, 'GEMINI_API_KEY')
            if has_api_key:
                key = settings.GEMINI_API_KEY
                key_valid = key and len(key) > 20 and key != 'YOUR_API_KEY_HERE'
                details = f"API Key: {key[:10]}... (length: {len(key)})"
            else:
                key_valid = False
                details = "❌ GEMINI_API_KEY not found in settings.py"
        else:
            key_valid = False
            details = "❌ Could not load Django settings"
        
    except Exception as e:
        key_valid = False
        details = f"❌ Error: {str(e)}"
    
    all_checks_passed &= check_with_status(
        "Checking GEMINI_API_KEY in settings",
        key_valid,
        details
    )
    
    # Check 6: Test API Key (if available)
    if genai_ok and key_valid:
        print_header("Check 6: Testing API Key")
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content("Say 'working' if you can read this")
            api_working = True
            details = f"✅ API responded: {response.text[:50]}"
        except Exception as e:
            api_working = False
            details = f"❌ API Error: {str(e)}"
        
        all_checks_passed &= check_with_status(
            "Testing Gemini API connection",
            api_working,
            details
        )
    
    # Check 7: Models
    print_header("Check 7: Database Models")
    try:
        from core.models import Category, Item, IDDocumentDetail
        models_ok = True
        
        # Check if categories exist
        category_count = Category.objects.count()
        details = f"Found {category_count} categories"
        
        if category_count == 0:
            details += "\n⚠️ WARNING: No categories in database. Create some first!"
            
    except Exception as e:
        models_ok = False
        details = f"❌ Error: {str(e)}"
    
    all_checks_passed &= check_with_status(
        "Checking database models",
        models_ok,
        details
    )
    
    # Check 8: URLs Configuration
    print_header("Check 8: URL Configuration")
    try:
        from django.urls import get_resolver
        from django.urls.exceptions import Resolver404
        
        resolver = get_resolver()
        
        # Check if analyze-image URL exists
        try:
            match = resolver.resolve('/analyze-image/')
            url_ok = True
            details = f"✅ URL configured: analyze_image view found"
        except Resolver404:
            url_ok = False
            details = "❌ URL not found - Add to urls.py: path('analyze-image/', views.analyze_image)"
            
    except Exception as e:
        url_ok = False
        details = f"❌ Error: {str(e)}"
    
    all_checks_passed &= check_with_status(
        "Checking URL configuration",
        url_ok,
        details
    )
    
    # Summary
    print_header("DIAGNOSTIC SUMMARY")
    
    if all_checks_passed:
        print("\n🎉 ALL CHECKS PASSED!")
        print("\nIf you're still having issues:")
        print("1. Make sure Django server is running")
        print("2. Check browser console (F12) for errors")
        print("3. Check Django terminal for error messages")
    else:
        print("\n⚠️ ISSUES FOUND - Fix the items marked with ❌ above")
        print("\nCommon Fixes:")
        print("\n1. Install missing packages:")
        print("   pip install google-generativeai Pillow")
        print("\n2. Add API key to settings.py:")
        print("   GEMINI_API_KEY = 'your_key_here'")
        print("\n3. Add URL to urls.py:")
        print("   path('analyze-image/', views.analyze_image, name='analyze_image')")
        print("\n4. Run migrations:")
        print("   python manage.py makemigrations")
        print("   python manage.py migrate")
        print("\n5. Create categories:")
        print("   python manage.py shell")
        print("   >>> from core.models import Category")
        print("   >>> Category.objects.create(name='General Items')")
    
    print("\n" + "=" * 60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDiagnostic interrupted by user")
    except Exception as e:
        print(f"\n\n❌ CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
