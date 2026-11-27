from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Category, Course
from .serializers import CategorySerializer, CourseSerializer


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class CourseListView(generics.ListAPIView):
    queryset = Course.objects.filter(status='approved')
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]


class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.filter(status='approved')
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]