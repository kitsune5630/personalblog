from rest_framework import viewsets, permissions
from core.models import PostsModel
from core.serializers import PostSerializer

class PostViewSet(viewsets.ModelViewSet):
    queryset = PostsModel.objects.all().select_related("author")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)