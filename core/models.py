from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid


# Custom User Model
class User(AbstractUser):
    ROLE_CHOICES = [
        ('user', 'Regular User'),
        ('moderator', 'Moderator'),
        ('admin', 'Administrator'),
    ]
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    is_verified = models.BooleanField(default=False)
    items_posted = models.IntegerField(default=0)
    items_claimed = models.IntegerField(default=0)
    items_returned = models.IntegerField(default=0)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.username} ({self.email})"


# Category Model
class Category(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default='bi-box')
    description = models.TextField(blank=True, null=True)
    items_count = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


# Item Model (MAIN — your real one)
class Item(models.Model):
    STATUS_CHOICES = [
        ('lost', 'Lost'),
        ('found', 'Found'),
        ('claimed', 'Claimed'),
        ('verified', 'Verified'),
        ('returned', 'Returned'),
        ('pending', 'Pending'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    
    # Item Details
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    color = models.CharField(max_length=100, blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    size = models.CharField(max_length=50, blank=True, null=True)
    special_marks = models.TextField(blank=True, null=True)
    
    # Electronics
    model_number = models.CharField(max_length=100, blank=True, null=True)
    serial_number = models.CharField(max_length=100, blank=True, null=True)
    
    # ID Document Partial Data
    document_type = models.CharField(max_length=50, blank=True, null=True)
    id_number_last4 = models.CharField(max_length=4, blank=True, null=True)
    full_name_initial = models.CharField(max_length=10, blank=True, null=True)
    
    # Images
    image1 = models.ImageField(upload_to='items/', blank=True, null=True)
    image2 = models.ImageField(upload_to='items/', blank=True, null=True)
    image3 = models.ImageField(upload_to='items/', blank=True, null=True)
    
    # Location & Date
    location = models.CharField(max_length=300)
    date_lost_found = models.DateField()
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    report_type = models.CharField(max_length=10, choices=[('lost', 'Lost'), ('found', 'Found')])

    # NEW FIELD — correctly placed
    contact_method = models.CharField(
        max_length=10,
        choices=[('email', 'Email'), ('phone', 'Phone'), ('both', 'Both')],
        default='both'
    )
    
    # Relations
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_items')
    claimer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='claimed_items')
    
    # Metadata
    report_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    views_count = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'items'
        ordering = ['-report_date']
        indexes = [
            models.Index(fields=['status', 'category']),
            models.Index(fields=['ticket_number']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.ticket_number:
            prefix = 'RC' + ('L' if self.report_type == 'lost' else 'F')
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            self.ticket_number = f"{prefix}-{timestamp[-8:]}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} - {self.ticket_number}"


# Message Model
class Message(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'messages'
        ordering = ['timestamp']
    
    def __str__(self):
        return f"Message from {self.sender.username} to {self.receiver.username}"


# Claim Model
class Claim(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('returned', 'Returned'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='claims')
    claimer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='my_claims')
    verification_info = models.TextField()
    claim_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    verifier = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_claims')
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True, null=True)
    return_date = models.DateTimeField(null=True, blank=True)
    return_method = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        db_table = 'claims'
        ordering = ['-claim_date']
    
    def __str__(self):
        return f"Claim for {self.item.name} by {self.claimer.username}"


# Match Model
class Match(models.Model):
    STATUS_CHOICES = [
        ('potential', 'Potential Match'),
        ('confirmed', 'Confirmed Match'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lost_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='lost_matches')
    found_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='found_matches')
    match_score = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='potential')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_matches')
    review_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'matches'
        ordering = ['-match_score', '-created_at']
        unique_together = ['lost_item', 'found_item']
    
    def __str__(self):
        return f"Match: {self.lost_item.name} <-> {self.found_item.name} ({self.match_score}%)"


# Comment Model
class Comment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('flagged', 'Flagged'),
        ('spam', 'Spam'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    content = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'comments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.item.name}"


# Testimonial Model
class Testimonial(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('published', 'Published'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='testimonials')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    text = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'testimonials'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Testimonial by {self.user.username} - {self.rating} stars"


# Notification Model
class Notification(models.Model):
    TYPE_CHOICES = [
        ('match', 'Potential Match Found'),
        ('claim', 'New Claim on Your Item'),
        ('message', 'New Message'),
        ('status', 'Item Status Update'),
        ('return', 'Item Returned'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"


# Report Model
class Report(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewing', 'Under Review'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    ]
    
    REASON_CHOICES = [
        ('spam', 'Spam'),
        ('inappropriate', 'Inappropriate Content'),
        ('fraud', 'Fraudulent Listing'),
        ('duplicate', 'Duplicate Item'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_made')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True, related_name='reports')
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, null=True, blank=True, related_name='reports')
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports_reviewed')
    review_date = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Report by {self.reporter.username}: {self.reason}"


# ID Document Detail (1–1 secure storage)
class IDDocumentDetail(models.Model):
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='id_detail')
    full_name = models.CharField(max_length=200, blank=True)
    full_id_number = models.CharField(max_length=20, blank=True, unique=True)
    date_of_birth = models.CharField(max_length=20, blank=True)
    first_initial = models.CharField(max_length=2, blank=True)
    last_initial = models.CharField(max_length=2, blank=True)
    id_number_last4 = models.CharField(max_length=4, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'id_document_details'
        verbose_name = "ID Document Detail"
        verbose_name_plural = "ID Document Details"

    def __str__(self):
        return f"Full ID data for {self.item.ticket_number}"
