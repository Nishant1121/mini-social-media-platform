"""
URL configuration for mini_social project.
Maps the paths to views in each respective application.
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

# Import views from each application
from accounts import views as accounts_views
from posts import views as posts_views
from social import views as social_views
from notifications import views as notifications_views

urlpatterns = [
    # Admin Panel
    path('admin/', admin.site.urls),
    
    # Redirect root path '/' to '/feed/'
    path('', lambda request: redirect('feed', permanent=False)),
    
    # Authentication & Profile Edit
    path('login/', accounts_views.login_view, name='login'),
    path('register/', accounts_views.register_view, name='register'),
    path('logout/', accounts_views.logout_view, name='logout'),
    path('edit-profile/', accounts_views.edit_profile, name='edit_profile'),
    
    # Home Feed & Post CRUD
    path('feed/', posts_views.feed_view, name='feed'),
    path('create-post/', posts_views.create_post, name='create_post'),
    path('post/<int:id>/', posts_views.post_detail, name='post_detail'),
    path('edit-post/<int:id>/', posts_views.edit_post, name='edit_post'),
    path('delete-post/<int:id>/', posts_views.delete_post, name='delete_post'),
    
    # AJAX Interactive Endpoints
    path('like/<int:id>/', posts_views.like_post, name='like_post'),
    path('comment/<int:id>/', posts_views.comment_view, name='comment'),
    path('follow/<str:username>/', social_views.follow_toggle, name='follow_toggle'),
    
    # Social Interactions
    path('profile/<str:username>/', social_views.profile_view, name='profile'),
    path('search/', social_views.search_view, name='search'),
    
    # Notifications List
    path('notifications/', notifications_views.notifications_list, name='notifications'),
]

# Serve media files uploaded by users during local development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
