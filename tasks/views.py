from django.shortcuts import render


# Create your views here.
ActivityLog.objects.create(
    user=request.user,
    action=f"Completed Task {task.title}"
)