from django.shortcuts import render

# Create your views here.
ActivityLog.objects.create(
    user=request.user,
    action=f"Created Project {project.name}"
)