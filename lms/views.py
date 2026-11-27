from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.shortcuts import get_object_or_404
from .models import *
from .serializers import * 
from accounts.models import * 
from django.db import transaction


class CategoryListView(generics.GenericAPIView):
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    def get(self, request):
        category = Category.objects.all()
        serializer = self.get_serializer(category, many=True)
        return Response(serializer.data)


class CourseListView(generics.GenericAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get(self, request):
        courses = Course.objects.filter(status='approved')
        serializer = self.get_serializer(courses, many=True)
        return Response(serializer.data)


class CourseDetailView(generics.GenericAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get(self, request, pk):
        course = get_object_or_404(Course,id=pk,status='approved')
        serializer = self.get_serializer(course)
        return Response(serializer.data)


class CourseRequestView(generics.GenericAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)

            return Response({'message': 'Course request sent successfully',
                'course': serializer.data},status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BuyCourseView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        course = get_object_or_404(Course,id=pk,status='approved')
        if PurchasedCourse.objects.filter(user=request.user,course=course).exists():
            return Response({'message': 'Course already purchased'},status=status.HTTP_400_BAD_REQUEST)
        balance = get_object_or_404(Balance, user=request.user)

        if balance.amount < course.price:
            return Response({'message': 'Insufficient balance'},status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            balance.amount -= course.price
            balance.save()
            PurchasedCourse.objects.create(user=request.user,course=course,price=course.price)
            BalanceTransaction.objects.create(user=request.user,transaction_type='purchase',amount=course.price)

        return Response({
            'message': 'Course purchased successfully',
            'balance': balance.amount}, status=status.HTTP_200_OK)    

class AcceptCourseView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        course = get_object_or_404(Course, id=pk)

        course.status = 'approved'
        course.save()
        return Response({'message': 'Course approved successfully'})


class RejectCourseView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        course = get_object_or_404(Course, id=pk)
        course.status = 'rejected'
        course.save()
        return Response({'message': 'Course rejected successfully'})    


class VideoLessonView(generics.GenericAPIView):
    serializer_class = VideoLessonSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        video = get_object_or_404(VideoLesson, id=pk)
        course = video.topic.course
        purchased = PurchasedCourse.objects.filter(user=request.user,course=course).exists()

        if not purchased:
            return Response({'message': 'You must buy this course first'},status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(video)
        return Response(serializer.data)    