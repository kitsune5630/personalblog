from rest_framework.routers import DefaultRouter
from .api.api_post import (
    PostViewSet, CommentViewSet, TagsViewSet
)
from .api.api_profile import ProfileListAPIView, ProfileDetailAPIView
from .api.api_pages import SearchAPIView
from django.urls import path, include

router = DefaultRouter()
router.register(r"posts", PostViewSet)
router.register(r"comments", CommentViewSet)
router.register(r"tags", TagsViewSet)

urlpatterns = [
    path("profiles/", ProfileListAPIView.as_view()),
    path("profiles/<int:pk>/", ProfileDetailAPIView.as_view()),
    path("search/", SearchAPIView.as_view()),

]

urlpatterns += router.urls
