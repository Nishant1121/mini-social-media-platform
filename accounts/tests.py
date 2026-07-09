from django.test import TestCase
from django.contrib.auth import get_user_model
from accounts.models import Profile

User = get_user_model()

class AccountsTestCase(TestCase):
    """
    Test suite for user accounts management.
    """
    def setUp(self):
        # Set up a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )

    def test_profile_creation_signal(self):
        """
        Verify that creating a User automatically generates a Profile.
        """
        self.assertIsNotNone(self.user.profile)
        self.assertEqual(self.user.profile.bio, '')
        self.assertEqual(self.user.profile.get_avatar_url, '/static/images/default_avatar.png')

    def test_user_attributes(self):
        """
        Verify custom user email constraint and representation.
        """
        self.assertEqual(str(self.user), 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
