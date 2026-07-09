from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    """
    Form for creating or updating a post.
    Caption is required, whereas the image upload is optional.
    """
    caption = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': "What's on your mind? Write a caption...",
            'class': 'form-input',
            'rows': 5,
            'maxlength': 1000
        }),
        required=True
    )
    image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-input-file',
            'accept': 'image/*'
        })
    )

    class Meta:
        model = Post
        fields = ('caption', 'image')

    def clean_caption(self):
        """
        Custom validation to ensure the caption is not just whitespace.
        """
        caption = self.cleaned_data.get('caption')
        if not caption or not caption.strip():
            raise forms.ValidationError("Caption is required and cannot be empty.")
        return caption.strip()
