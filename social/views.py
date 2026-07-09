from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST

from .models import Follow
from notifications.models import Notification

User = get_user_model()

@login_required
def profile_view(request, username):
    """
    Renders a user's profile page containing their bio, profile photo,
    follower and following statistics, and a grid of their posts.
    """
    profile_user = get_object_or_404(User.objects.select_related('profile'), username=username)
    posts = profile_user.posts.all().order_by('-created_at')
    
    # Calculate statistics
    posts_count = posts.count()
    followers_count = profile_user.follower_relations.count()
    following_count = profile_user.following_relations.count()
    
    # Check if the logged-in user is following this profile
    is_following = request.user.following_relations.filter(following=profile_user).exists()
    
    context = {
        'profile_user': profile_user,
        'posts': posts,
        'posts_count': posts_count,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following
    }
    return render(request, 'social/profile.html', context)


@login_required
@require_POST
def follow_toggle(request, username):
    """
    AJAX endpoint to follow or unfollow a user.
    Prevents self-following and returns updated follow counts as JSON.
    """
    target_user = get_object_or_404(User, username=username)
    
    # Users cannot follow themselves
    if target_user == request.user:
        return JsonResponse({
            'status': 'error',
            'message': 'You cannot follow yourself.'
        }, status=400)
        
    follow_relation = Follow.objects.filter(follower=request.user, following=target_user)
    
    if follow_relation.exists():
        # Unfollow
        follow_relation.delete()
        followed = False
        # Remove follow notification
        Notification.objects.filter(
            recipient=target_user,
            sender=request.user,
            notification_type='follow'
        ).delete()
    else:
        # Follow
        Follow.objects.create(follower=request.user, following=target_user)
        followed = True
        # Trigger notification
        Notification.objects.create(
            recipient=target_user,
            sender=request.user,
            notification_type='follow'
        )
        
    return JsonResponse({
        'followed': followed,
        'followers_count': target_user.follower_relations.count(),
        'following_count': target_user.following_relations.count()
    })


@login_required
def search_view(request):
    """
    Handles searching users by their username.
    """
    query = request.GET.get('q', '').strip()
    results = []
    
    if query:
        # Find usernames matching query, excluding the current logged-in user
        results = User.objects.filter(
            username__icontains=query
        ).exclude(id=request.user.id).select_related('profile')
        
    context = {
        'query': query,
        'results': results
    }
    return render(request, 'social/search.html', context)
