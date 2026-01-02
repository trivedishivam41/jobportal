from django.contrib import admin
from .models import JobSeeker, JobPost, JobApplication
from .models import JobProvider


@admin.register(JobProvider)
class JobProviderAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'company_email', 'user')


@admin.register(JobSeeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')


@admin.register(JobPost)
class JobPostAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'provider', 'created_at')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'job', 'seeker', 'applied_at')
