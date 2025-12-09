# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

import google.generativeai as genai
from PIL import Image
import io
import re
import json
from django.conf import settings

from .models import (
    User, Category, Item, Message, Claim, Match, 
    Comment, Testimonial, Notification, Report, IDDocumentDetail
)
from .forms import (
    UserRegistrationForm, UserLoginForm, ItemPostForm, 
    ItemReportForm, ClaimForm, MessageForm
)

# Configure Gemini once (using Django settings)
# genai.configure(api_key=settings.GEMINI_API_KEY)

@csrf_exempt
@require_POST
@login_required
def analyze_image(request):
    """
    AI-powered image analysis for automatic item detection
    """
    if 'image' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'No image provided'})
    
    image_file = request.FILES['image']
    
    try:
        # Load image
        image = Image.open(image_file)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # FIXED: Use working model name
        model = genai.GenerativeModel('gemini-2.5-flash')  # ← THIS FIXES THE 404!
        
        # Your prompt stays the same (it's perfect)
        prompt = """
        Analyze this image and provide detailed information in JSON format.

        IMPORTANT INSTRUCTIONS:
        1. Identify if this is an ID card/document (national ID, passport, driver's license, student ID, etc.)
        2. If it's an ID card, extract ALL text carefully, especially:
           - Full name (first and last name)
           - ID number (typically 8 digits for Kenyan IDs)
           - Date of birth
        3. If it's a regular item (not ID), describe it thoroughly

        Return ONLY valid JSON in this exact format:

        For ID Documents:
        {
          "is_id_document": true,
          "document_type": "id/passport/license/student/other",
          "item_name": "National ID Card",
          "category": "ID Documents",
          "full_name": "John Doe",
          "first_initial": "J.",
          "last_initial": "D.",
          "full_id_number": "12345678",
          "id_last4": "5678",
          "date_of_birth": "1990-03-15",
          "color": "card color",
          "description": "Brief description"
        }

        For Regular Items (electronics, bags, jewelry, etc.):
        {
          "is_id_document": false,
          "item_name": "Specific item name",
          "category": "Electronics/General Items/Jewelry/Wallet/Pets/Other",
          "brand": "Brand name if visible",
          "color": "Primary color(s)",
          "description": "Detailed 2-3 sentence description including distinguishing features, condition, and any visible marks or text"
        }

        CRITICAL:
        - For IDs: Extract the FULL name and ID number accurately
        - Be specific with colors
        - If it's electronics, identify brand and model
        - Make descriptions detailed enough to help identify the item
        - Return ONLY the JSON, no other text
        """
        
        # Analyze image
        response = model.generate_content([prompt, image])
        
        # Parse response
        response_text = response.text.strip()
        
        # Clean up response - remove markdown code blocks if present
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        # Parse JSON
        analysis_data = json.loads(response_text)
        
        # Map category to database category
        category_mapping = {
            'electronics': 'Electronics',
            'id documents': 'ID Documents',
            'general items': 'General Items',
            'jewelry': 'Jewelry',
            'wallet': 'Wallet',
            'pets': 'Pet/Animal',
            'other': 'Other'
        }
        
        category_name = analysis_data.get('category', 'Other').lower()
        mapped_category = category_mapping.get(category_name, 'Other')
        
        # Get category ID from database
        try:
            category = Category.objects.get(name=mapped_category)
            category_id = category.id
        except Category.DoesNotExist:
            # Create if missing
            category = Category.objects.create(name=mapped_category)
            category_id = category.id
        
        # Prepare response data
        result = {
            'success': True,
            'category_id': category_id,
            'category_name': mapped_category,
            'item_name': analysis_data.get('item_name', ''),
            'color': analysis_data.get('color', ''),
            'description': analysis_data.get('description', ''),
            'brand': analysis_data.get('brand', ''),
            'is_id_document': analysis_data.get('is_id_document', False)
        }
        
        # Add ID-specific fields if it's an ID document
        if analysis_data.get('is_id_document'):
            result.update({
                'document_type': analysis_data.get('document_type', 'id'),
                'full_name': analysis_data.get('full_name', ''),
                'first_initial': analysis_data.get('first_initial', ''),
                'last_initial': analysis_data.get('last_initial', ''),
                'full_id_number': analysis_data.get('full_id_number', ''),
                'id_last4': analysis_data.get('id_last4', ''),
                'date_of_birth': analysis_data.get('date_of_birth', '')
            })
        
        return JsonResponse(result)
        
    except json.JSONDecodeError as e:
        return JsonResponse({
            'success': False,
            'error': f'Failed to parse AI response: {str(e)}',
            'raw_response': response_text if 'response_text' in locals() else 'No response'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Analysis failed: {str(e)}'
        })
    


def index(request):
    """Home page with recently reported items"""
    # Get recently reported items (last 5)
    recent_items = Item.objects.filter(
        is_active=True
    ).select_related('category', 'reporter').order_by('-report_date')[:5]
    
    # Get published testimonials
    testimonials = Testimonial.objects.filter(
        status='published'
    ).select_related('user').order_by('-published_at')[:6]
    
    # Get statistics
    stats = {
        'total_items': Item.objects.filter(is_active=True).count(),
        'items_returned': Item.objects.filter(status='returned').count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'categories': Category.objects.filter(is_active=True).count(),
    }
    
    context = {
        'recent_items': recent_items,
        'testimonials': testimonials,
        'stats': stats,
    }
    return render(request, 'index.html', context)


def auth_view(request):
    """Combined login and registration page"""
    if request.user.is_authenticated:
        return redirect('index')
    
    login_form = UserLoginForm()
    register_form = UserRegistrationForm()
    
    if request.method == 'POST':
        if 'login' in request.POST:
            login_form = UserLoginForm(request.POST)
            if login_form.is_valid():
                email = login_form.cleaned_data['email']
                password = login_form.cleaned_data['password']
                
                # Authenticate user
                user = authenticate(request, username=email, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.username}!')
                    return redirect('index')
                else:
                    messages.error(request, 'Invalid email or password.')
        
        elif 'register' in request.POST:
            register_form = UserRegistrationForm(request.POST)
            if register_form.is_valid():
                user = register_form.save()
                login(request, user)
                messages.success(request, f'Welcome to ReClaim, {user.username}! Your account has been created.')
                return redirect('index')
    
    context = {
        'login_form': login_form,
        'register_form': register_form,
    }
    return render(request, 'auth.html', context)


@login_required
def logout_view(request):
    """Logout user"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('index')


@login_required
def post_lost(request):
    if request.method == 'POST':
        form = ItemPostForm(request.POST, request.FILES)  # ← instance with ()
        if form.is_valid():
            item = form.save(commit=False)
            item.reporter = request.user
            item.report_type = 'found'
            item.status = 'pending'
            item.contact_method = form.cleaned_data.get('contact_method', 'both')

            # Handle initials
            first = form.cleaned_data.get('first_initial', '')
            last = form.cleaned_data.get('last_initial', '')
            if first and last:
                item.full_name_initial = f"{first}.{last}."

            item.save()

            # Save full OCR data for IDs
            if 'id' in item.category.name.lower():
                IDDocumentDetail.objects.update_or_create(
                    item=item,
                    defaults={
                        'full_name': form.cleaned_data.get('full_name', ''),
                        'full_id_number': form.cleaned_data.get('full_id_number', ''),
                        'date_of_birth': form.cleaned_data.get('date_of_birth', ''),
                        'first_initial': first,
                        'last_initial': last,
                        'id_number_last4': form.cleaned_data.get('id_number_last4', ''),
                    }
                )

            # Stats
            request.user.items_posted += 1
            request.user.save()
            item.category.items_count += 1
            item.category.save()

            messages.success(request, f'Found item posted! #{item.ticket_number}')
            return redirect('searchlost')
    else:
        form = ItemPostForm()   # ← MUST HAVE () HERE

    categories = Category.objects.filter(is_active=True)
    return render(request, 'postlost.html', {
        'form': form,           # ← lowercase 'form', not 'ItemPostForm'
        'categories': categories
    })

@login_required
def report_lost(request):
    """Report a lost item with AI-enhanced detection"""
    if request.method == 'POST':
        form = ItemReportForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.reporter = request.user
            item.report_type = 'lost'  # Key difference
            item.status = 'pending'
            item.contact_method = request.POST.get('contact_method', 'both')
            
            # Handle initials for ID docs
            first = request.POST.get('first_initial', '')
            last = request.POST.get('last_initial', '')
            if first and last:
                item.full_name_initial = f"{first}.{last}."
            item.save()

            # Handle OCR full data for IDs (same as post_lost)
            if item.category.name.lower() in ['id documents', 'id document']:
                full_name = request.POST.get('full_name', '')
                full_id = request.POST.get('full_id_number', '')
                dob = request.POST.get('date_of_birth', '')
                
                if full_name or full_id:
                    IDDocumentDetail.objects.update_or_create(
                        item=item,
                        defaults={
                            'full_name': full_name,
                            'full_id_number': full_id,
                            'date_of_birth': dob,
                            'first_initial': first,
                            'last_initial': last,
                            'id_number_last4': request.POST.get('id_number_last4', ''),
                        }
                    )

            # Update stats
            request.user.items_posted += 1
            request.user.save()
            item.category.items_count += 1
            item.category.save()
            
            # Try to find potential matches
            find_potential_matches(item)
            
            messages.success(request, f'Lost item "{item.name}" reported successfully! Ticket: {item.ticket_number}')
            return redirect('searchlost')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ItemReportForm()

    categories = Category.objects.filter(is_active=True)
    context = {
        'form': form,
        'categories': categories,
    }
    return render(request, 'reportlost.html', context)


def search_lost(request):
    """Search and browse lost/found items"""
    # Get filter parameters
    category_id = request.GET.get('category', '')
    location = request.GET.get('location', '')
    date_from = request.GET.get('date_from', '')
    color = request.GET.get('color', '')
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', '-report_date')
    
    # Base queryset
    items = Item.objects.filter(
        is_active=True,
        status__in=['pending', 'found', 'lost']
    ).select_related('category', 'reporter')
    
    # Apply filters
    if category_id:
        items = items.filter(category_id=category_id)
    
    if location:
        items = items.filter(location__icontains=location)
    
    if date_from:
        items = items.filter(date_lost_found__gte=date_from)
    
    if color:
        items = items.filter(color__icontains=color)
    
    if search_query:
        items = items.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Apply sorting
    valid_sorts = {
        '-report_date': '-report_date',
        'report_date': 'report_date',
        'name': 'name',
    }
    items = items.order_by(valid_sorts.get(sort_by, '-report_date'))
    
    # Pagination
    paginator = Paginator(items, 12)  # 12 items per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Get all categories for filter
    categories = Category.objects.filter(is_active=True).order_by('name')
    
    context = {
        'page_obj': page_obj,
        'items': page_obj,
        'categories': categories,
        'total_items': items.count(),
        'filters': {
            'category': category_id,
            'location': location,
            'date_from': date_from,
            'color': color,
            'search': search_query,
            'sort': sort_by,
        }
    }
    return render(request, 'searchlost.html', context)


def item_detail(request, ticket_number):
    """View item details"""
    item = get_object_or_404(
        Item.objects.select_related('category', 'reporter', 'claimer'),
        ticket_number=ticket_number,
        is_active=True
    )
    
    # Increment view count
    item.views_count += 1
    item.save(update_fields=['views_count'])
    
    # Get comments
    comments = item.comments.filter(
        status='approved',
        parent=None
    ).select_related('user').prefetch_related('replies')
    
    # Get existing claims if user is logged in
    user_claim = None
    if request.user.is_authenticated:
        user_claim = item.claims.filter(claimer=request.user).first()
    
    context = {
        'item': item,
        'comments': comments,
        'user_claim': user_claim,
    }
    return render(request, 'item_detail.html', context)


@login_required
def claim_item(request, ticket_number):
    """Claim an item"""
    item = get_object_or_404(Item, ticket_number=ticket_number, is_active=True)
    
    # Check if user already claimed this item
    existing_claim = Claim.objects.filter(item=item, claimer=request.user).first()
    if existing_claim:
        messages.warning(request, 'You have already claimed this item.')
        return redirect('item_detail', ticket_number=ticket_number)
    
    if request.method == 'POST':
        form = ClaimForm(request.POST)
        if form.is_valid():
            claim = form.save(commit=False)
            claim.item = item
            claim.claimer = request.user
            claim.status = 'pending'
            claim.save()
            
            # Update item status
            item.status = 'claimed'
            item.claimer = request.user
            item.save()
            
            # Create notification for item reporter
            Notification.objects.create(
                user=item.reporter,
                notification_type='claim',
                title='New Claim on Your Item',
                message=f'{request.user.username} has claimed your item: {item.name}',
                item=item
            )
            
            messages.success(request, 'Your claim has been submitted successfully!')
            return redirect('item_detail', ticket_number=ticket_number)
    else:
        form = ClaimForm()
    
    context = {
        'form': form,
        'item': item,
    }
    return render(request, 'claim_item.html', context)


@login_required
def verify_identity(request, ticket_number):
    """Verify identity for ID documents"""
    item = get_object_or_404(Item, ticket_number=ticket_number, is_active=True)
    
    if item.category.name != 'ID Documents':
        messages.error(request, 'This item does not require identity verification.')
        return redirect('item_detail', ticket_number=ticket_number)
    
    if request.method == 'POST':
        # Get verification data
        full_name = request.POST.get('full_name')
        id_number = request.POST.get('id_number')
        dob = request.POST.get('dob')
        
        # Basic verification (you can add more complex logic)
        # Check if initial matches
        name_parts = full_name.split()
        if len(name_parts) >= 2:
            first_initial = name_parts[0][0].upper() + '.'
            last_initial = name_parts[-1][0].upper() + '.'
            
            # Check if it matches stored initials
            if item.full_name_initial == f"{first_initial} {last_initial}":
                # Check last 4 digits of ID
                if item.id_number_last4 == id_number[-4:]:
                    return JsonResponse({
                        'success': True,
                        'message': 'Identity verified successfully!'
                    })
        
        return JsonResponse({
            'success': False,
            'message': 'Verification failed. Please check your details.'
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def send_message(request, ticket_number):
    """Send a message about an item"""
    item = get_object_or_404(Item, ticket_number=ticket_number, is_active=True)
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.item = item
            message.sender = request.user
            
            # Determine receiver
            if request.user == item.reporter:
                # If sender is the reporter, send to claimer
                if item.claimer:
                    message.receiver = item.claimer
                else:
                    messages.error(request, 'No one has claimed this item yet.')
                    return redirect('item_detail', ticket_number=ticket_number)
            else:
                # If sender is not the reporter, send to reporter
                message.receiver = item.reporter
            
            message.save()
            
            # Create notification
            Notification.objects.create(
                user=message.receiver,
                notification_type='message',
                title='New Message',
                message=f'{request.user.username} sent you a message about {item.name}',
                item=item
            )
            
            messages.success(request, 'Message sent successfully!')
            return redirect('item_detail', ticket_number=ticket_number)
    
    return redirect('item_detail', ticket_number=ticket_number)


@login_required
def dashboard(request):
    """User dashboard"""
    # Get user's items
    posted_items = Item.objects.filter(
        reporter=request.user,
        is_active=True
    ).select_related('category').order_by('-report_date')[:10]
    
    # Get user's claims
    claims = Claim.objects.filter(
        claimer=request.user
    ).select_related('item', 'item__category').order_by('-claim_date')[:10]
    
    # Get user's messages
    messages_received = Message.objects.filter(
        receiver=request.user
    ).select_related('sender', 'item').order_by('-timestamp')[:10]
    
    # Get notifications
    notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')[:10]
    
    context = {
        'posted_items': posted_items,
        'claims': claims,
        'messages': messages_received,
        'notifications': notifications,
    }
    return render(request, 'dashboard.html', context)


def find_potential_matches(lost_item):
    """Find potential matches for a lost item"""
    # Get all found items in the same category
    found_items = Item.objects.filter(
        report_type='found',
        category=lost_item.category,
        is_active=True,
        status__in=['pending', 'found']
    )
    
    for found_item in found_items:
        score = calculate_match_score(lost_item, found_item)
        
        if score >= 50:  # Minimum 50% match
            # Create match
            Match.objects.get_or_create(
                lost_item=lost_item,
                found_item=found_item,
                defaults={
                    'match_score': score,
                    'status': 'potential'
                }
            )
            
            # Notify both users
            Notification.objects.create(
                user=lost_item.reporter,
                notification_type='match',
                title='Potential Match Found!',
                message=f'We found a potential match for your lost item: {lost_item.name}',
                item=lost_item
            )


def calculate_match_score(lost_item, found_item):
    """Calculate matching score between two items"""
    score = 0
    
    # Category match (already filtered, so +20)
    score += 20
    
    # Color match
    if lost_item.color and found_item.color:
        if lost_item.color.lower() == found_item.color.lower():
            score += 20
    
    # Brand match
    if lost_item.brand and found_item.brand:
        if lost_item.brand.lower() == found_item.brand.lower():
            score += 15
    
    # Location proximity (simplified)
    if lost_item.location and found_item.location:
        if lost_item.location.lower() in found_item.location.lower() or \
           found_item.location.lower() in lost_item.location.lower():
            score += 15
    
    # Date proximity (within 7 days)
    date_diff = abs((lost_item.date_lost_found - found_item.date_lost_found).days)
    if date_diff <= 7:
        score += max(0, 15 - date_diff * 2)
    
    # Description similarity (simplified)
    lost_words = set(lost_item.description.lower().split())
    found_words = set(found_item.description.lower().split())
    common_words = lost_words.intersection(found_words)
    if len(common_words) > 3:
        score += 15
    
    # ID Document bonus match (if both are IDs)
    if lost_item.category.name == 'ID Documents' and found_item.category.name == 'ID Documents':
        if lost_item.id_number_last4 == found_item.id_number_last4:
            score += 40  # High match for same last 4 digits
    
    return min(score, 100)  # Cap at 100