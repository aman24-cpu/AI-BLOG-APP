from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),
    path("generate-blog/", views.generate_blog, name="generate_blog"),
    path("blog-list/", views.blog_list, name="blog_list"),
    path("blog-details/<int:pk>/", views.blog_detail, name="blog_detail"),
]
