from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Profile

class ProfileInline(admin.StackedInline):
    """
    Allows editing the Profile model inline from the User admin page.
    """
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile Info'


class CustomUserAdmin(UserAdmin):
    """
    Custom UserAdmin configuration that integrates Profile fields.
    """
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)


class ProfileAdmin(admin.ModelAdmin):
    """
    Separate Profile admin list display and search.
    """
    list_display = ('user', 'bio_excerpt', 'profile_picture_preview')
    search_fields = ('user__username', 'bio')

    def bio_excerpt(self, obj):
        return obj.bio[:50] + '...' if len(obj.bio) > 50 else obj.bio
    bio_excerpt.short_description = 'Bio Excerpt'

    def profile_picture_preview(self, obj):
        if obj.profile_picture:
            return "Has Picture"
        return "No Picture"
    profile_picture_preview.short_description = 'Avatar'


admin.site.register(User, CustomUserAdmin)
admin.site.register(Profile, ProfileAdmin)
