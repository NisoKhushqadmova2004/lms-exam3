from rest_framework import serializers
from .models import Category, Course, Topic, VideoLesson, PurchasedCourse


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class VideoLessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoLesson
        fields = '__all__'


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    topics = TopicSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source='category.name',read_only=True)
    author_name = serializers.CharField(source='author.username',read_only=True)

    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'description',
            'category',
            'category_name',
            'author',
            'author_name',
            'author_info',
            'price',
            'status',
            'topics',
            'created_at'
        ]
        read_only_fields = ['author', 'status', 'created_at']


class PurchasedCourseSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title',read_only=True)

    class Meta:
        model = PurchasedCourse
        fields = '__all__'
        read_only_fields = ['user', 'price', 'purchased_at']
