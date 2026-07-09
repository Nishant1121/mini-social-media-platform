from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import Follow

User = get_user_model()

class SocialTestCase(TestCase):
    """
    Test suite for follow relationship modeling.
    """
    def setUp(self):
        self.user1 = User.objects.create_user(username='john', email='john@ex.com', password='pw1')
        self.user2 = User.objects.create_user(username='doe', email='doe@ex.com', password='pw2')

    def test_follow_flow(self):
        """
        Verify standard follow relationship updates.
        """
        follow = Follow.objects.create(follower=self.user1, following=self.user2)
        self.assertEqual(self.user1.following_relations.count(), 1)
        self.assertEqual(self.user2.follower_relations.count(), 1)
        self.assertEqual(str(follow), "john followed doe")

    def test_duplicate_follow_raises_error(self):
        """
        Verify unique constraint prevents duplicate follows.
        """
        Follow.objects.create(follower=self.user1, following=self.user2)
        # Because we call self.full_clean() in model.save(), Django raises a ValidationError
        with self.assertRaises(ValidationError):
            Follow.objects.create(follower=self.user1, following=self.user2)

    def test_self_following_raises_validation_error(self):
        """
        Verify validation blocks a user from following themselves.
        """
        with self.assertRaises(ValidationError):
            Follow.objects.create(follower=self.user1, following=self.user1)
