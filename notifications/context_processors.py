def unread_notifications_count(request):
    """
    Context processor to make the count of unread notifications
    available across all templates for authenticated users.
    """
    if request.user.is_authenticated:
        # We will use the related name 'notifications_received' in the Notification model
        count = request.user.notifications_received.filter(is_read=False).count()
        return {'unread_notifications_count': count}
    return {'unread_notifications_count': 0}
