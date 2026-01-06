from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('search/', views.student_search, name='student_search'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add/', views.student_create, name='student_create'),
    path('edit/<int:id>/', views.student_update, name='student_update'),
    path('delete/<int:id>/', views.student_delete, name='student_delete'),
    path('export-excel/', views.export_students_excel, name='export_students_excel'),
]
