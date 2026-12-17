from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('projects/', views.projects, name='projects'),
    path('certifications/', views.certifications, name='certifications'),
    path('contact/', views.contact, name='contact'),
    path('certifications/view/<slug:slug>/', views.certificate_image, name='certificate_image'),
    path('privacy/', views.privacy_policy, name='privacy_policy'),
]
