from rest_framework.routers import DefaultRouter
from .api.api_post import (
    PostViewSet, CommentViewSet, TagsViewSet, VoteAPIView
)
from .api.api_profile import ProfileListAPIView, ProfileDetailAPIView
from .api.api_pages import SearchAPIView
from django.urls import path, include

router = DefaultRouter()
router.register(r"posts", PostViewSet, basename="posts")
router.register(r"comments", CommentViewSet, basename="comments")
router.register(r"tags", TagsViewSet, basename="tags")

urlpatterns = [
    path("profiles/", ProfileListAPIView.as_view(), name="profile-list"),
    path("profiles/<int:pk>/", ProfileDetailAPIView.as_view(), name="profile-details"),
    path("search/", SearchAPIView.as_view(), name="search"),
    path("votes/", VoteAPIView.as_view(), name='votes'),
]

urlpatterns += router.urls
