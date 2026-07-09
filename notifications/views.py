from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification

@login_required
def notifications_list(request):
    """
    Retrieves all notifications for the authenticated user and renders them.
    Upon viewing, all unread notifications are marked as read.
    """
    notifications = request.user.notifications_received.select_related(
        'sender', 'sender__profile', 'post'
    ).all()
    
    # Identify unread notifications and mark them as read
    unread_notifications = notifications.filter(is_read=False)
    if unread_notifications.exists():
        unread_notifications.update(is_read=True)
        
    return render(request, 'notifications/notifications_list.html', {'notifications': notifications})
