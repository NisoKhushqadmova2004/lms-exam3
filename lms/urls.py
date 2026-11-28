from django.urls import path
from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view()),
    path('categories/<int:pk>/', CategoryDetailView.as_view()),
    path('courses/', CourseListView.as_view()),
    path('courses/<int:pk>/', CourseDetailView.as_view()),
    path('courses/request/', CourseRequestView.as_view()),
    path('courses/<int:pk>/buy/', BuyCourseView.as_view()),
    path('courses/<int:pk>/accept/', AcceptCourseView.as_view()),
    path('courses/<int:pk>/reject/', RejectCourseView.as_view()),
    path('courses/<int:pk>/manage/', CourseUpdateDeleteView.as_view()),
    path('topics/', TopicListView.as_view()),
    path('topics/<int:pk>/', TopicDetailView.as_view()),
    path('videos/<int:pk>/', VideoLessonView.as_view()),
    path('video-lessons/', VideoLessonListView.as_view()),
    path('video-lessons/<int:pk>/', VideoLessonDetailView.as_view()),
    path('my-courses/', MyPurchasedCoursesView.as_view()),
]