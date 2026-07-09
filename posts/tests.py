from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from .models import Post, Comment, Like

User = get_user_model()

class PostsTestCase(TestCase):
    """
    Test suite for post, comment, and like models.
    """
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', email='u1@ex.com', password='pw1')
        self.user2 = User.objects.create_user(username='user2', email='u2@ex.com', password='pw2')
        self.post = Post.objects.create(author=self.user1, caption="Hello World")

    def test_post_creation(self):
        """
        Verify that a post is created with the correct defaults.
        """
        self.assertEqual(self.post.caption, "Hello World")
        self.assertEqual(self.post.author, self.user1)
        self.assertEqual(self.post.total_likes, 0)
        self.assertEqual(self.post.total_comments, 0)

    def test_post_like_mechanism(self):
        """
        Verify liking a post and the unique constraint preventing duplicate likes.
        """
        like = Like.objects.create(post=self.post, user=self.user2)
        self.assertEqual(self.post.total_likes, 1)

        # Attempt duplicate like and verify it raises IntegrityError
        with self.assertRaises(IntegrityError):
            Like.objects.create(post=self.post, user=self.user2)

    def test_comment_submission(self):
        """
        Verify comments can be added and relate properly to posts.
        """
        comment = Comment.objects.create(post=self.post, author=self.user2, content="Nice post!")
        self.assertEqual(self.post.total_comments, 1)
        self.assertEqual(comment.content, "Nice post!")
