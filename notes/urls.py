from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_user, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_user, name='logout'),
    path('subjects/', views.subjects_library, name='subjects_library'),
    path('subjects/add/', views.add_subject, name='add_subject'),
    path('subjects/<int:subject_id>/', views.subject_reader, name='subject_reader'),
    path('subjects/<int:subject_id>/update/', views.update_subject, name='update_subject'),
    path('subjects/<int:subject_id>/delete/', views.delete_subject, name='delete_subject'),
    path('subjects/<int:subject_id>/questions/add/', views.add_question, name='add_question'),
    path('subjects/<int:subject_id>/questions/<int:question_id>/update/', views.update_question, name='update_question'),
    path('subjects/<int:subject_id>/questions/<int:question_id>/delete/', views.delete_question, name='delete_question'),
]
