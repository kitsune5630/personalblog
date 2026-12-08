from rest_framework.routers import DefaultRouter
from .api.api_post import PostViewSet

router = DefaultRouter()
router.register(r"posts", PostViewSet)
urlpatterns = router.urls
