from django.urls import path
from . import views

urlpatterns = [
    path('index/', views.index, name='index'),
    path('postlost/', views.postlost, name='postlost'),
    path('reportlost/', views.reportlost, name='reportlost'),
    path('searchlost/', views.searchlost, name='searchlost'),
    path('auth/', views.auth, name='auth'),
    path('analyze-image/', views.analyze_image, name='analyze_image'),
]
