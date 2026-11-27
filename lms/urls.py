from django.urls import path
from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view()),
    path('courses/', CourseListView.as_view()),
    path('courses/<int:pk>/', CourseDetailView.as_view()),
    path('courses/request/', CourseRequestView.as_view()),
    path('courses/<int:pk>/buy/', BuyCourseView.as_view()),
    path('videos/<int:pk>/', VideoLessonView.as_view()),
    path('courses/<int:pk>/accept/', AcceptCourseView.as_view()),
    path('courses/<int:pk>/reject/', RejectCourseView.as_view()),
]
