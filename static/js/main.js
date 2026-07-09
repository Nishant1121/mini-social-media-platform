/* ==========================================================================
   MINI SOCIAL MEDIA PLATFORM - CORE JAVASCRIPT (ES6 VANILLA JS)
   Handles all AJAX requests (Likes, Follows, Comments) and UI micro-interactions
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // Initialize common listeners and interactions
    initPostDropdowns();
    initImageUploadPreview();
    initCommentInputValidation();
    initFlashToasts();
});

/* --- CSRF Token Helper --- */
function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute('content') : '';
}

/* --- Flash Message Auto-Dismiss --- */
function initFlashToasts() {
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(toast => {
        // Auto remove after 5 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-20px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 5000);
    });
}

/* --- Dropdown Menu Actions for Post Owners --- */
function initPostDropdowns() {
    // Close dropdowns when clicking outside
    document.addEventListener('click', (event) => {
        if (!event.target.closest('.post-menu-dropdown')) {
            const dropdowns = document.querySelectorAll('.post-menu-content');
            dropdowns.forEach(dropdown => dropdown.classList.remove('show'));
        }
    });
}

function togglePostDropdown(button) {
    const dropdownContent = button.nextElementSibling;
    // Close other open dropdowns first
    document.querySelectorAll('.post-menu-content').forEach(dropdown => {
        if (dropdown !== dropdownContent) {
            dropdown.classList.remove('show');
        }
    });
    // Toggle clicked dropdown
    dropdownContent.classList.toggle('show');
}

/* --- Asynchronous AJAX Post Liking --- */
async function toggleLike(postId, button) {
    const url = `/like/${postId}/`;
    const csrfToken = getCsrfToken();
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrfToken
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        const icon = button.querySelector('i');
        const countSpan = button.querySelector('.like-count');
        
        // Update total like count
        countSpan.textContent = data.total_likes;
        
        // Toggle liked class and heart icons
        if (data.liked) {
            button.classList.add('liked');
            icon.className = 'fa-solid fa-heart';
            // Trigger micro-scale animation
            icon.style.transform = 'scale(1.3)';
            setTimeout(() => icon.style.transform = 'scale(1)', 150);
        } else {
            button.classList.remove('liked');
            icon.className = 'fa-regular fa-heart';
        }
        
    } catch (error) {
        console.error('Error toggling like:', error);
        showToast('error', 'Unable to complete action. Please try again.');
    }
}

/* --- Asynchronous AJAX Follow Toggle --- */
async function toggleFollow(username, button) {
    const url = `/follow/${username}/`;
    const csrfToken = getCsrfToken();
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrfToken
            }
        });
        
        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.message || 'Error occurred');
        }
        
        const data = await response.json();
        
        // Update followers counter if present on the profile page
        const followersCountSpan = document.getElementById('profileFollowersCount');
        if (followersCountSpan) {
            followersCountSpan.textContent = data.followers_count;
        }
        
        // Toggle button UI between primary and outline
        if (data.followed) {
            button.className = 'btn btn-outline btn-sm';
            button.innerHTML = `<i class="fa-solid fa-user-minus"></i> <span>Unfollow</span>`;
            showToast('success', `You followed @${username}`);
        } else {
            button.className = 'btn btn-primary btn-sm';
            button.innerHTML = `<i class="fa-solid fa-user-plus"></i> <span>Follow</span>`;
            showToast('success', `You unfollowed @${username}`);
        }
        
    } catch (error) {
        console.error('Error toggling follow:', error);
        showToast('error', error.message || 'Unable to update follow state.');
    }
}

/* --- Asynchronous AJAX Comment Management --- */
function initCommentInputValidation() {
    const commentInput = document.getElementById('commentInput');
    const commentSubmitBtn = document.getElementById('commentSubmitBtn');
    
    if (commentInput && commentSubmitBtn) {
        commentInput.addEventListener('input', () => {
            const hasText = commentInput.value.trim().length > 0;
            commentSubmitBtn.disabled = !hasText;
        });
    }
}

async function submitComment(event, postId) {
    event.preventDefault();
    const commentInput = document.getElementById('commentInput');
    const commentText = commentInput.value.trim();
    if (!commentText) return;
    
    const url = `/comment/${postId}/`;
    const csrfToken = getCsrfToken();
    const commentSubmitBtn = document.getElementById('commentSubmitBtn');
    
    // Disable input and button while submitting
    commentInput.disabled = true;
    commentSubmitBtn.disabled = true;
    
    const formData = new URLSearchParams();
    formData.append('content', commentText);
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrfToken
            },
            body: formData
        });
        
        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.message || 'Error creating comment.');
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            // Clear input and restore state
            commentInput.value = '';
            
            // Remove Empty Comments State if visible
            const emptyState = document.getElementById('emptyCommentsState');
            if (emptyState) {
                emptyState.remove();
            }
            
            // Prepend new comment to list
            const commentsList = document.getElementById('commentsList');
            const comment = data.comment;
            
            const commentHtml = `
                <div class="comment-item" id="comment-${comment.id}">
                    <a href="/profile/${comment.author}/">
                        <img src="${comment.author_avatar}" alt="${comment.author}" class="avatar-small">
                    </a>
                    <div class="comment-body">
                        <div class="comment-bubble glass">
                            <div class="comment-header">
                                <a href="/profile/${comment.author}/" class="comment-username">${comment.author}</a>
                                <span class="comment-time">Just now</span>
                            </div>
                            <p class="comment-text">${escapeHtml(comment.content)}</p>
                        </div>
                        <button class="comment-delete-btn" onclick="deleteComment(${comment.id})" title="Delete Comment">
                            <i class="fa-regular fa-trash-can"></i>
                        </button>
                    </div>
                </div>
            `;
            commentsList.insertAdjacentHTML('afterbegin', commentHtml);
            
            // Update comments counters on the page
            updateCommentCounters(1);
            showToast('success', 'Comment posted!');
        }
        
    } catch (error) {
        console.error('Error submitting comment:', error);
        showToast('error', error.message || 'Unable to post comment.');
    } finally {
        commentInput.disabled = false;
        commentInput.focus();
    }
}

async function deleteComment(commentId) {
    if (!confirm('Are you sure you want to delete this comment?')) return;
    
    const url = `/comment/${commentId}/`;
    const csrfToken = getCsrfToken();
    
    try {
        const response = await fetch(url, {
            method: 'DELETE',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrfToken
            }
        });
        
        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.message || 'Could not delete comment.');
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            const commentElem = document.getElementById(`comment-${commentId}`);
            if (commentElem) {
                // Fade out animation
                commentElem.style.opacity = '0';
                commentElem.style.transform = 'translateX(-20px)';
                commentElem.style.transition = 'all 0.3s ease';
                setTimeout(() => {
                    commentElem.remove();
                    
                    // Show Empty Comments state if empty
                    const commentsList = document.getElementById('commentsList');
                    if (commentsList.children.length === 0) {
                        const emptyHtml = `
                            <div class="empty-comments" id="emptyCommentsState">
                                <i class="fa-regular fa-comment-dots empty-comment-icon"></i>
                                <p>No comments yet. Start the conversation!</p>
                            </div>
                        `;
                        commentsList.innerHTML = emptyHtml;
                    }
                }, 300);
            }
            
            // Decrement comment counters
            updateCommentCounters(-1);
            showToast('success', 'Comment deleted.');
        }
    } catch (error) {
        console.error('Error deleting comment:', error);
        showToast('error', error.message || 'Unable to delete comment.');
    }
}

function updateCommentCounters(change) {
    // Update detail page comment count header
    const detailCounter = document.getElementById('detailsCommentCount');
    if (detailCounter) {
        detailCounter.textContent = parseInt(detailCounter.textContent) + change;
    }
    
    // Update feed card comment count if on page
    const currentPostId = document.querySelector('article.post-card')?.getAttribute('data-post-id');
    if (currentPostId) {
        const feedCardCounter = document.querySelector(`article[data-post-id="${currentPostId}"] .comment-count`);
        if (feedCardCounter) {
            feedCardCounter.textContent = parseInt(feedCardCounter.textContent) + change;
        }
    }
}

/* --- Local Image Upload Previews --- */
function initImageUploadPreview() {
    // 1. Post Creation Image Preview
    const imageInput = document.querySelector('.form-input-file');
    const imagePreview = document.getElementById('imagePreview');
    const dragContent = document.getElementById('dragContent');
    const removeBtn = document.getElementById('removeImageBtn');
    
    if (imageInput && imagePreview) {
        // Trigger file picker when drag area is clicked
        const dragArea = document.getElementById('imageDragArea');
        dragArea.addEventListener('click', (e) => {
            if (e.target !== removeBtn && !removeBtn.contains(e.target)) {
                imageInput.click();
            }
        });

        imageInput.addEventListener('change', () => {
            const file = imageInput.files[0];
            if (file) {
                if (!file.type.startsWith('image/')) {
                    showToast('error', 'Please upload an image file.');
                    imageInput.value = '';
                    return;
                }
                const reader = new FileReader();
                reader.onload = (e) => {
                    imagePreview.src = e.target.result;
                    imagePreview.style.display = 'block';
                    dragContent.style.display = 'none';
                    removeBtn.style.display = 'flex';
                };
                reader.readAsDataURL(file);
            }
        });

        removeBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            imageInput.value = '';
            imagePreview.src = '#';
            imagePreview.style.display = 'none';
            dragContent.style.display = 'flex';
            removeBtn.style.display = 'none';
        });
    }

    // 2. Profile Avatar Edit Preview
    const avatarInput = document.getElementById('id_profile_picture');
    const avatarPreview = document.getElementById('avatarPreview');
    if (avatarInput && avatarPreview) {
        avatarInput.addEventListener('change', () => {
            const file = avatarInput.files[0];
            if (file) {
                if (!file.type.startsWith('image/')) {
                    showToast('error', 'Please upload a valid photo.');
                    avatarInput.value = '';
                    return;
                }
                const reader = new FileReader();
                reader.onload = (e) => {
                    avatarPreview.src = e.target.result;
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // 3. Post Caption character counter
    const captionTextarea = document.getElementById('id_caption');
    const charCounter = document.getElementById('charCount');
    if (captionTextarea && charCounter) {
        captionTextarea.addEventListener('input', () => {
            const count = captionTextarea.value.length;
            charCounter.textContent = count;
            if (count > 900) {
                charCounter.style.color = 'var(--warning)';
            } else if (count >= 1000) {
                charCounter.style.color = 'var(--danger)';
            } else {
                charCounter.style.color = 'var(--text-muted)';
            }
        });
    }
}

/* --- Utility Helpers --- */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, function(m) { return map[m]; });
}

function showToast(type, message) {
    // Check if toast-container exists
    let container = document.getElementById('toastContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    
    // Create new toast element
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const iconClass = type === 'success' ? 'fa-circle-check' : (type === 'error' ? 'fa-circle-exclamation' : 'fa-circle-info');
    
    toast.innerHTML = `
        <div class="toast-content">
            <i class="fa-solid ${iconClass}"></i>
            <span>${message}</span>
        </div>
        <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;
    
    container.appendChild(toast);
    
    // Auto dismiss
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(-20px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}
