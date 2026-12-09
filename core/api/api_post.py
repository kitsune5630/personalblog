from rest_framework import viewsets, permissions
from core.models import PostsModel, CommentModel, TagsModel
from core.serializers import PostSerializer, CommentSerializer, TagSerializer

class PostViewSet(viewsets.ModelViewSet):
    queryset = PostsModel.objects.all().select_related("author")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    # lookup_field = "slug" # ключ по slug, а не id

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class CommentViewSet(viewsets.ModelViewSet):
    queryset = CommentModel.objects.all().select_related("author")
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class TagsViewSet(viewsets.ModelViewSet):
    queryset = TagsModel.objects.all().prefetch_related("posts")
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
