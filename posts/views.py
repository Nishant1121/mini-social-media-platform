from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from django.views.decorators.http import require_POST

from .models import Post, Comment, Like
from .forms import PostForm
from notifications.models import Notification

@login_required
def feed_view(request):
    """
    Renders the homepage feed.
    Displays posts from users that the current user follows, plus their own posts.
    If the feed would be empty (e.g. new user), falls back to showing all platform posts.
    """
    # Retrieve the list of user IDs that the current user is following
    following_ids = request.user.following_relations.values_list('following_id', flat=True)
    
    # Filter posts: authored by followed users OR by the current user
    posts = Post.objects.filter(
        Q(author_id__in=following_ids) | Q(author=request.user)
    ).distinct().select_related('author', 'author__profile').prefetch_related('likes', 'comments')
    
    # Fallback: if no posts are found, show all posts so the UI is active and engaging
    is_fallback = False
    if not posts.exists():
        posts = Post.objects.all().select_related('author', 'author__profile').prefetch_related('likes', 'comments')
        is_fallback = True
        
    # Get IDs of posts the current user has liked to toggle state on the frontend
    user_likes = request.user.likes.values_list('post_id', flat=True)
    
    context = {
        'posts': posts,
        'user_likes': list(user_likes),
        'is_fallback': is_fallback
    }
    return render(request, 'posts/feed.html', context)


@login_required
def create_post(request):
    """
    Handles creating a new post with a caption and optional image.
    """
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Post created successfully!")
            return redirect('feed')
        else:
            messages.error(request, "Failed to create post. Check details below.")
    else:
        form = PostForm()
    return render(request, 'posts/create_post.html', {'form': form})


@login_required
def post_detail(request, id):
    """
    Displays a single post's details along with its comment section.
    """
    post = get_object_or_404(Post.objects.select_related('author', 'author__profile'), id=id)
    comments = post.comments.select_related('author', 'author__profile').all()
    user_liked = post.likes.filter(user=request.user).exists()
    
    context = {
        'post': post,
        'comments': comments,
        'user_liked': user_liked
    }
    return render(request, 'posts/post_detail.html', context)


@login_required
def edit_post(request, id):
    """
    Handles editing a post. Restricts updates to the post author.
    """
    post = get_object_or_404(Post, id=id)
    
    # Permission check
    if post.author != request.user:
        return HttpResponseForbidden("You are not allowed to edit this post.")
        
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('post_detail', id=post.id)
        else:
            messages.error(request, "Failed to update post.")
    else:
        form = PostForm(instance=post)
    return render(request, 'posts/edit_post.html', {'form': form, 'post': post})


@login_required
def delete_post(request, id):
    """
    Handles deleting a post. Restricts deletion to the post author.
    """
    post = get_object_or_404(Post, id=id)
    
    # Permission check
    if post.author != request.user:
        return HttpResponseForbidden("You are not allowed to delete this post.")
        
    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('feed')
        
    return render(request, 'posts/delete_post.html', {'post': post})


@login_required
@require_POST
def like_post(request, id):
    """
    AJAX endpoint to like/unlike a post.
    Creates or deletes a Like object and returns JSON.
    """
    post = get_object_or_404(Post, id=id)
    like_query = Like.objects.filter(post=post, user=request.user)
    
    if like_query.exists():
        # Unlike
        like_query.delete()
        liked = False
        # Clean up related notification if exists
        Notification.objects.filter(
            recipient=post.author,
            sender=request.user,
            notification_type='like',
            post=post
        ).delete()
    else:
        # Like
        Like.objects.create(post=post, user=request.user)
        liked = True
        # Trigger notification if liking someone else's post
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='like',
                post=post
            )
            
    return JsonResponse({
        'liked': liked,
        'total_likes': post.likes.count()
    })


@login_required
def comment_view(request, id):
    """
    AJAX endpoint handling comment creation and comment deletion.
    If POST: Creates a comment on Post with ID 'id' (which is the post_id).
    If DELETE (or POST with action=delete): Deletes comment with ID 'id' (which is comment_id).
    """
    if request.method == 'DELETE' or (request.method == 'POST' and request.POST.get('action') == 'delete'):
        # Delete comment workflow: 'id' represents the comment ID
        comment = get_object_or_404(Comment, id=id)
        
        # Only comment author or post author can delete a comment
        if comment.author != request.user and comment.post.author != request.user:
            return JsonResponse({'status': 'error', 'message': 'Permission denied.'}, status=403)
            
        comment.delete()
        # Clean up notifications associated with this comment
        # Note: Since notification is created on action, deleting comment should clean up comment notifications
        Notification.objects.filter(
            recipient=comment.post.author,
            sender=comment.author,
            notification_type='comment',
            post=comment.post
        ).delete()
        
        return JsonResponse({'status': 'success', 'message': 'Comment deleted successfully.'})
        
    elif request.method == 'POST':
        # Create comment workflow: 'id' represents the post ID
        post = get_object_or_404(Post, id=id)
        content = request.POST.get('content', '').strip()
        
        if not content:
            return JsonResponse({'status': 'error', 'message': 'Comment text cannot be empty.'}, status=400)
            
        comment = Comment.objects.create(
            post=post,
            author=request.user,
            content=content
        )
        
        # Trigger notification if commenting on someone else's post
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='comment',
                post=post
            )
            
        return JsonResponse({
            'status': 'success',
            'comment': {
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'author_avatar': comment.author.profile.get_avatar_url,
                'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M'),
                'is_owner': True
            }
        })
        
    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)
