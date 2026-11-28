from django.contrib import admin
from .models import Category, Course, Topic, VideoLesson, PurchasedCourse

admin.site.register(Category)
admin.site.register(Course)
admin.site.register(Topic)
admin.site.register(VideoLesson)
admin.site.register(PurchasedCourse)