from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload, name='upload'),
    path('analysis/<int:doc_id>/', views.analysis, name='analysis'),
    path('chat/<int:doc_id>/', views.chat, name='chat'),
]