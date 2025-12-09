# forms.py - Updated to handle AI-populated fields
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Item, Claim, Message, Comment, Testimonial, Category
from django.core.exceptions import ValidationError


class UserRegistrationForm(UserCreationForm):
    """User registration form"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        })
    )
    username = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'John Doe'
        })
    )
    phone_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+254 712 345 678'
        })
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password'
        })
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter your password'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password1', 'password2']
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data.get('phone_number')
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    """User login form"""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password'
        })
    )


# forms.py
class ItemPostForm(forms.ModelForm):
    # Hidden OCR fields (filled by Gemini)
    full_name = forms.CharField(widget=forms.HiddenInput(), required=False)
    full_id_number = forms.CharField(widget=forms.HiddenInput(), required=False)
    date_of_birth = forms.CharField(widget=forms.HiddenInput(), required=False)

    

    # Public partial fields for IDs
    first_initial = forms.CharField(max_length=2, required=False)
    last_initial = forms.CharField(max_length=2, required=False)

    contact_method = forms.ChoiceField(
        choices=[('email', 'Email'), ('phone', 'Phone'), ('both', 'Both')],
        widget=forms.Select(attrs={'class': 'form-select form-input'})
    )

    class Meta:
        model = Item
        fields = '__all__'  # ← This is the magic line

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control form-input', 'placeholder': 'e.g., Blue iPhone'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control form-input'}),
            'category': forms.Select(attrs={'class': 'form-select form-input', 'id': 'itemCategory'}),
            'location': forms.TextInput(attrs={'class': 'form-control form-input'}),
            'date_lost_found': forms.DateInput(attrs={'type': 'date', 'class': 'form-control form-input'}),
            'document_type': forms.Select(attrs={'class': 'form-select form-input'}),
        }

class ItemReportForm(forms.ModelForm):
    """Form for reporting lost items – FIXED VERSION"""
    
    class Meta:
        model = Item
        fields = '__all__'   # ← THIS IS THE ONLY LINE THAT MATTERS
        
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'e.g., Black Backpack'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control form-input',
                'rows': 4,
                'placeholder': 'Describe the item in detail...'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select form-input',
                'id': 'itemCategory'
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'e.g., Black, Red, Blue'
            }),
            'brand': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'e.g., Apple, Samsung'
            }),
            'size': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'e.g., Large, Medium'
            }),
            'special_marks': forms.Textarea(attrs={
                'class': 'form-control form-input',
                'rows': 3,
                'placeholder': 'Any unique identifying features...'
            }),
            'model_number': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'e.g., iPhone 13 Pro'
            }),
            'serial_number': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'Full serial number or IMEI'
            }),
            'image1': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image2': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'image3': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'location': forms.TextInput(attrs={
                'class': 'form-control form-input',
                'placeholder': 'Where did you lose it?'
            }),
            'date_lost_found': forms.DateInput(attrs={
                'class': 'form-control form-input',
                'type': 'date'
            }),
        }

        

class ClaimForm(forms.ModelForm):
    """Form for claiming an item"""
    
    class Meta:
        model = Claim
        fields = ['verification_info']
        widgets = {
            'verification_info': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Please provide details to verify ownership (e.g., unique features, serial numbers, etc.)'
            })
        }
        labels = {
            'verification_info': 'Verification Details'
        }


class MessageForm(forms.ModelForm):
    """Form for sending messages"""
    
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Type your message...'
            })
        }
        labels = {
            'content': 'Message'
        }


class CommentForm(forms.ModelForm):
    """Form for commenting on items"""
    
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add a comment...'
            })
        }
        labels = {
            'content': ''
        }


class TestimonialForm(forms.ModelForm):
    """Form for submitting testimonials"""
    
    class Meta:
        model = Testimonial
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(attrs={
                'class': 'form-select'
            }, choices=[(i, f'{i} Stars') for i in range(1, 6)]),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience...'
            })
        }