# management/commands/load_sample_data.py
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from core.models import (
    User, Category, Item, Message, Claim, Match,
    Comment, Testimonial, Notification, Report
)
import uuid


class Command(BaseCommand):
    help = 'Load sample data for testing ReClaim Lost & Found system'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Loading sample data...'))
        
        # Clear existing data
        self.stdout.write('Clearing existing data...')
        User.objects.all().delete()
        Category.objects.all().delete()
        Item.objects.all().delete()
        
        # Create Categories
        self.stdout.write('Creating categories...')
        categories = [
            Category.objects.create(
                name='Electronics',
                icon='bi-phone',
                description='Phones, laptops, tablets, and electronic devices',
                items_count=12
            ),
            Category.objects.create(
                name='ID Documents',
                icon='bi-card-heading',
                description='National IDs, passports, driver\'s licenses, student IDs',
                items_count=8
            ),
            Category.objects.create(
                name='Wallet & Money',
                icon='bi-wallet2',
                description='Wallets, purses, cash, credit cards',
                items_count=15
            ),
            Category.objects.create(
                name='Keys',
                icon='bi-key',
                description='House keys, car keys, keychains',
                items_count=10
            ),
            Category.objects.create(
                name='Bags & Luggage',
                icon='bi-bag',
                description='Backpacks, handbags, suitcases, briefcases',
                items_count=9
            ),
            Category.objects.create(
                name='Jewelry & Accessories',
                icon='bi-gem',
                description='Watches, rings, necklaces, bracelets',
                items_count=6
            ),
        ]
        self.stdout.write(self.style.SUCCESS(f'Created {len(categories)} categories'))
        
        # Create Users
        self.stdout.write('Creating users...')
        admin_user = User.objects.create(
            id=uuid.UUID('550e8400-e29b-41d4-a716-446655440001'),
            username='admin',
            email='admin@reclaim.co.ke',
            password=make_password('admin123'),
            first_name='Admin',
            last_name='User',
            phone_number='+254712345678',
            role='admin',
            is_verified=True,
            is_staff=True,
            is_superuser=True,
            items_returned=5
        )
        
        sarah = User.objects.create(
            id=uuid.UUID('550e8400-e29b-41d4-a716-446655440002'),
            username='sarah_m',
            email='sarah.m@example.com',
            password=make_password('password123'),
            first_name='Sarah',
            last_name='Mwangi',
            phone_number='+254723456789',
            role='user',
            is_verified=True,
            items_posted=3,
            items_claimed=1,
            items_returned=1
        )
        
        john = User.objects.create(
            id=uuid.UUID('550e8400-e29b-41d4-a716-446655440003'),
            username='john_k',
            email='john.k@example.com',
            password=make_password('password123'),
            first_name='John',
            last_name='Kamau',
            phone_number='+254734567890',
            role='user',
            is_verified=True,
            items_posted=5,
            items_claimed=2,
            items_returned=2
        )
        
        moderator = User.objects.create(
            id=uuid.UUID('550e8400-e29b-41d4-a716-446655440004'),
            username='moderator',
            email='moderator@reclaim.co.ke',
            password=make_password('mod123'),
            first_name='Jane',
            last_name='Doe',
            phone_number='+254745678901',
            role='moderator',
            is_verified=True,
            is_staff=True
        )
        
        grace = User.objects.create(
            id=uuid.UUID('550e8400-e29b-41d4-a716-446655440005'),
            username='grace_w',
            email='grace.w@example.com',
            password=make_password('password123'),
            first_name='Grace',
            last_name='Wanjiru',
            phone_number='+254756789012',
            role='user',
            is_verified=True,
            items_posted=2
        )
        
        self.stdout.write(self.style.SUCCESS('Created 5 users'))
        
        # Create Items
        self.stdout.write('Creating items...')
        
        iphone = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440001'),
            name='iPhone 13 Pro',
            description='Blue iPhone 13 Pro with a cracked screen protector. Has a black case with initials "JD".',
            category=categories[0],
            color='Blue',
            brand='Apple',
            model_number='iPhone 13 Pro',
            serial_number='3456',
            location='Westlands, Nairobi - Near Sarit Centre',
            date_lost_found='2025-12-05',
            status='found',
            report_type='found',
            reporter=sarah,
            views_count=45,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        wallet = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440002'),
            name='Brown Leather Wallet',
            description='Brown leather wallet with zipper pocket. Contains some cards and ID.',
            category=categories[2],
            color='Brown',
            brand='Tommy Hilfiger',
            location='CBD, Nairobi - Near Bus Station',
            date_lost_found='2025-12-04',
            status='claimed',
            report_type='found',
            reporter=john,
            views_count=67,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        keys = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440003'),
            name='Car Keys with Toyota Remote',
            description='Silver Toyota car keys with blue keychain.',
            category=categories[3],
            color='Silver',
            brand='Toyota',
            special_marks='Blue keychain with initials',
            location='Kilimani - Parking Lot',
            date_lost_found='2025-12-03',
            status='verified',
            report_type='found',
            reporter=john,
            views_count=34,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        backpack = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440004'),
            name='Black North Face Backpack',
            description='Backpack with laptop inside. Has UoN stickers.',
            category=categories[4],
            color='Black',
            brand='The North Face',
            special_marks='University of Nairobi stickers',
            location='Sarit Centre - Food Court',
            date_lost_found='2025-12-02',
            status='pending',
            report_type='found',
            reporter=grace,
            views_count=28,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        watch = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440005'),
            name='Silver Casio Watch',
            description='Silver Casio watch with small scratch.',
            category=categories[5],
            color='Silver',
            brand='Casio',
            special_marks='Small scratch on face',
            location='Karen - Gym Entrance',
            date_lost_found='2025-12-01',
            status='found',
            report_type='found',
            reporter=sarah,
            views_count=19,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        id_card = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440006'),
            name='National ID Card',
            description='ID card found near library.',
            category=categories[1],
            document_type='National ID',
            id_number_last4='6789',
            full_name_initial='J. D.',
            location='UoN Library',
            date_lost_found='2025-11-30',
            status='verified',
            report_type='found',
            reporter=grace,
            views_count=52,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        lost_phone = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440007'),
            name='Samsung Galaxy S21',
            description='Lost Samsung S21 with purple case.',
            category=categories[0],
            color='Purple',
            brand='Samsung',
            model_number='Galaxy S21',
            special_marks='Crack on corner, purple case',
            location='Ngong Road - Java House',
            date_lost_found='2025-12-05',
            status='lost',
            report_type='lost',
            reporter=john,
            views_count=15,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        lost_backpack = Item.objects.create(
            id=uuid.UUID('650e8400-e29b-41d4-a716-446655440008'),
            name='Blue Sports Backpack',
            description='Lost blue Adidas backpack with gym clothes.',
            category=categories[4],
            color='Blue',
            brand='Adidas',
            special_marks='Gym clothes + red bottle',
            location='Yaya Centre - Gym',
            date_lost_found='2025-12-04',
            status='lost',
            report_type='lost',
            reporter=sarah,
            views_count=23,
            ticket_number=f"TIC-{uuid.uuid4().hex[:8]}"
        )
        
        self.stdout.write(self.style.SUCCESS('Created 8 items'))
        
        # Create Testimonials
        self.stdout.write('Creating testimonials...')
        Testimonial.objects.create(
            user=sarah,
            rating=5,
            text='Amazing service! Found my wallet in 2 hours.',
            status='published',
            published_at=timezone.now()
        )
        
        Testimonial.objects.create(
            user=john,
            rating=5,
            text='Verification process was smooth.',
            status='published',
            published_at=timezone.now()
        )
        
        Testimonial.objects.create(
            user=grace,
            rating=4,
            text='Great platform but needs more locations.',
            status='pending'
        )
        
        self.stdout.write(self.style.SUCCESS('Created 3 testimonials'))
        
        # Create Comments
        self.stdout.write('Creating comments...')
        comment1 = Comment.objects.create(
            item=iphone,
            user=john,
            content='Is this the blue one with cracked screen protector?',
            status='approved'
        )
        
        Comment.objects.create(
            item=iphone,
            user=admin_user,
            parent=comment1,
            content='Yes, matches your description. Please verify ownership.',
            status='approved'
        )
        
        Comment.objects.create(
            item=wallet,
            user=grace,
            content='Thank you! My cards and ID were inside.',
            status='approved'
        )
        
        self.stdout.write(self.style.SUCCESS('Created 3 comments'))
        
        # Create Notifications
        self.stdout.write('Creating notifications...')
        Notification.objects.create(
            user=john,
            notification_type='match',
            title='Potential Match Found!',
            message='We found an item matching your lost phone.',
            item=iphone,
            is_read=False
        )
        
        Notification.objects.create(
            user=sarah,
            notification_type='claim',
            title='New Claim on Your Item',
            message='Someone claimed the wallet you found.',
            item=wallet,
            is_read=False
        )
        
        self.stdout.write(self.style.SUCCESS('Created 2 notifications'))
        
        self.stdout.write(self.style.SUCCESS('✓ Sample data loaded successfully!'))
        self.stdout.write(self.style.SUCCESS('\nLogin credentials:'))
        self.stdout.write(f'  Admin: admin / admin123')
        self.stdout.write(f'  Moderator: moderator / mod123')
        self.stdout.write(f'  Users: sarah_m, john_k, grace_w / password123')
