"""
URL configuration for reclaim project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# urls.py (app-level)
from django.urls import path
from core import views



urlpatterns = [
    # Public pages
    path('', views.index, name='index'),
    path('auth/', views.auth_view, name='auth'),
    path('logout/', views.logout_view, name='logout'),
    
    # Item pages
    path('post-found/', views.post_lost, name='postlost'),
    path('report-lost/', views.report_lost, name='reportlost'),
    path('search/', views.search_lost, name='searchlost'),
    path('item/<str:ticket_number>/', views.item_detail, name='item_detail'),
    
    # Claim and verification
    path('item/<str:ticket_number>/claim/', views.claim_item, name='claim_item'),
    path('item/<str:ticket_number>/verify/', views.verify_identity, name='verify_identity'),
    path('item/<str:ticket_number>/message/', views.send_message, name='send_message'),
    
    # User dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Image analysis
    path('analyze-image/', views.analyze_image, name='analyze_image'),
]