from django.contrib import admin
from .models import Post, Comment, Like

class CommentInline(admin.TabularInline):
    """
    Allows viewing and deleting comments directly from the Post detail admin page.
    """
    model = Comment
    extra = 0


class PostAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Post model.
    """
    list_display = ('author', 'caption_excerpt', 'created_at', 'total_likes', 'total_comments')
    list_filter = ('created_at', 'author')
    search_fields = ('caption', 'author__username')
    inlines = [CommentInline]

    def caption_excerpt(self, obj):
        return obj.caption[:50] + '...' if len(obj.caption) > 50 else obj.caption
    caption_excerpt.short_description = 'Caption'


class CommentAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Comment model.
    """
    list_display = ('author', 'post', 'content_excerpt', 'created_at')
    list_filter = ('created_at', 'author')
    search_fields = ('content', 'author__username')

    def content_excerpt(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_excerpt.short_description = 'Comment Text'


class LikeAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Like model.
    """
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__id')


admin.site.register(Post, PostAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(Like, LikeAdmin)
