from rest_framework import generics
from rest_framework.permissions import ( AllowAny, IsAuthenticated, IsAdminUser)
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.db import transaction
from .models import *
from .serializers import *
from .permissions import IsAdminOrTeacherCreate
from .filters import CourseFilter
from .pagination import CoursePagination
from accounts.models import Balance, BalanceTransaction
from rest_framework import status



class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrTeacherCreate]


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrTeacherCreate]



class CourseListView(generics.ListAPIView):
    queryset = Course.objects.filter( status='approved').select_related('category', 'author').prefetch_related('topics')
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend,SearchFilter,OrderingFilter]

    filterset_class = CourseFilter
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'created_at', 'title']
    ordering = ['-created_at']
    pagination_class = CoursePagination


class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.filter(status='approved').select_related('category', 'author').prefetch_related('topics')
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]


class CourseUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAdminUser]


class CourseRequestView(generics.CreateAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAdminOrTeacherCreate]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)

        return Response({'message': 'Course request sent successfully','course': serializer.data},status=status.HTTP_201_CREATED)


class BuyCourseView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():
            course = get_object_or_404(Course.objects.filter(status='approved'),id=pk)
            if PurchasedCourse.objects.filter(user=request.user,course=course).exists():
                return Response({'message': 'Course already purchased'}, status=status.HTTP_400_BAD_REQUEST)

            balance = get_object_or_404(Balance.objects.select_for_update(),user=request.user)

            if balance.amount < course.price:
                return Response({'message': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)
            balance.amount -= course.price
            balance.save()

            PurchasedCourse.objects.create(user=request.user,course=course, price=course.price)
            BalanceTransaction.objects.create(user=request.user,transaction_type='purchase',amount=course.price)

        return Response({'message': 'Course purchased successfully','balance': balance.amount}, status=status.HTTP_200_OK)


class MyPurchasedCoursesView(generics.ListAPIView):
    serializer_class = PurchasedCourseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PurchasedCourse.objects.filter(user=self.request.user).select_related('course')



class AcceptCourseView(generics.GenericAPIView):
    queryset = Course.objects.all()
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        course = self.get_object()
        course.status = 'approved'
        course.save()
        return Response({'message': 'Course approved successfully'})


class RejectCourseView(generics.GenericAPIView):
    queryset = Course.objects.all()
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        course = self.get_object()
        course.status = 'rejected'
        course.save()
        return Response({'message': 'Course rejected successfully'})



class TopicListView(generics.ListCreateAPIView):
    queryset = Topic.objects.select_related('course')
    serializer_class = TopicSerializer
    permission_classes = [IsAdminOrTeacherCreate]


class TopicDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Topic.objects.select_related('course')
    serializer_class = TopicSerializer
    permission_classes = [IsAdminOrTeacherCreate]


class VideoLessonListView(generics.ListCreateAPIView):
    serializer_class = VideoLessonSerializer
    permission_classes = [IsAdminOrTeacherCreate]

    def get_queryset(self):
        if self.request.user.is_staff:
            return VideoLesson.objects.select_related('topic', 'topic__course')

        if not self.request.user.is_authenticated:
            return VideoLesson.objects.none()
        purchased_courses = PurchasedCourse.objects.filter(user=self.request.user).values_list('course_id', flat=True)

        return VideoLesson.objects.filter(topic__course_id__in=purchased_courses).select_related('topic', 'topic__course')


class VideoLessonDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = VideoLessonSerializer
    permission_classes = [IsAdminOrTeacherCreate]

    def get_queryset(self):
        if self.request.user.is_staff:
            return VideoLesson.objects.select_related(
                'topic', 'topic__course'
            )

        if not self.request.user.is_authenticated:
            return VideoLesson.objects.none()

        purchased_courses = PurchasedCourse.objects.filter(user=self.request.user).values_list('course_id', flat=True)
        return VideoLesson.objects.filter(topic__course_id__in=purchased_courses).select_related('topic', 'topic__course')



class VideoLessonView(generics.RetrieveAPIView):
    queryset = VideoLesson.objects.select_related('topic', 'topic__course')
    serializer_class = VideoLessonSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        video = super().get_object()
        course = video.topic.course
        purchased = PurchasedCourse.objects.filter(user=self.request.user,course=course).exists()

        if not purchased and not self.request.user.is_staff:
            raise PermissionDenied('You must buy this course first')

        return video
