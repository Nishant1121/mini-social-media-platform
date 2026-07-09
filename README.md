# Mini Social Media Platform

A complete, production-ready, and lightweight Mini Social Media Platform built with **Django** on the backend and **Vanilla HTML5, CSS3, and JavaScript (ES6)** on the frontend. No heavyweight frameworks or CSS libraries (like Bootstrap or Tailwind) were used, allowing for absolute control over styling and performance.

## Project Overview

This platform features a beautiful, glassmorphic dark-theme user interface inspired by modern platforms. It supports user registration and session-based authentication, real-time AJAX-driven interactions for likes and follows, dynamic comment posting and deletion, image uploading with live front-end preview, instant user search, and a notification dashboard.

---

## Features

1. **Authentication**: Form-validated registration, login, and logout. Protected decorators secure views.
2. **User Profiles**: Profiles with photos, bio, followers count, following count, total post counts, and post grids.
3. **Feed**: Chronological feed with support for optional post images and dynamic comment/like statistics.
4. **Post Management**: Users can create, update, and delete their own posts.
5. **AJAX Like System**: Seamless like/unlike toggle without page reloads.
6. **AJAX Follow System**: Follow/unfollow other users with live counter updates.
7. **Comment Section**: Add comments and delete your own comments dynamically using AJAC (Fetch API).
8. **Simple Notifications**: Receives real-time alerts when someone likes your post or follows you.
9. **Instant Search**: Search profiles instantly by username.
10. **Responsive Design**: Elegant layout tailored for desktop, tablet, and mobile displays.

---

## Folder Structure

```text
mini_social_platform/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── mini_social/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── posts/
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── social/
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── notifications/
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates/
│   └── base.html
└── static/
    ├── css/
    │   └── styles.css
    ├── js/
    │   └── main.js
    └── images/
        └── default_avatar.png
```

---

## Database Schema

```mermaid
erDiagram
    USER ||--|| PROFILE : has
    USER ||--o{ POST : creates
    USER ||--o{ COMMENT : writes
    USER ||--o{ LIKE : performs
    USER ||--o{ FOLLOW : "follower / following"
    USER ||--o{ NOTIFICATION : receives

    POST ||--o{ COMMENT : has
    POST ||--o{ LIKE : receives
    POST ||--o{ NOTIFICATION : references

    PROFILE {
        int id PK
        image profile_picture
        text bio
    }
    POST {
        int id PK
        text caption
        image image
        datetime created_at
    }
    COMMENT {
        int id PK
        text content
        datetime created_at
    }
    LIKE {
        int id PK
        datetime created_at
    }
    FOLLOW {
        int id PK
        datetime created_at
    }
    NOTIFICATION {
        int id PK
        string notification_type
        boolean is_read
        datetime created_at
    }
```

---

## Installation & Setup

Follow these steps to run the application locally:

### 1. Clone the repository and navigate to the directory
```bash
git clone https://github.com/YOUR_USERNAME/mini-social-media-platform.git
cd mini-social-media-platform
```

### 2. Set up a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Perform Migrations
```bash
python manage.py migrate
```

### 5. Create a Superuser (Admin)
```bash
python manage.py createsuperuser
```

### 6. Run the Server
```bash
python manage.py runserver
```

Now, navigate to `http://127.0.0.1:8000/` in your browser. Access the admin dashboard at `http://127.0.0.1:8000/admin/`.

---

## Future Improvements

1. **Direct Messaging (DMs)**: Private chat using Django Channels and WebSockets.
2. **Post bookmarks / saves**: A tab in the profile page showing saved posts.
3. **Hashtags and Mentions**: Parse post captions to create links to search topics or tag users.
4. **Infinite scroll**: Asynchronous feed loading using Intersection Observer API.
5. **Two-Factor Authentication (2FA)**: Strengthen user accounts security.
