from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response 
from core.models import PostsModel
from core.serializers import PostSerializer

class SearchAPIView(APIView):
    """
    API для поиска
    get_queryset(): получение списка обьектов модели PostsModel
    get(): GET запрос на поиск /?
    """
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def get_queryset(self):
        return (
            PostsModel.objects
                .select_related("author", "author__profile")
                .prefetch_related("tags")
        )

    def get(self, request):
        results = self.get_queryset()
        title = request.query_params.get('title')
        author = request.query_params.get('author')
        tag = request.query_params.getlist('tag')
        if title:
            results = results.filter(title__icontains=title)
        if tag:
            for t in tag:
                results = results.filter(tags__name=t)
            results = results.distinct()
        if author:
            results = results.filter(author__username=author)
        serializer = PostSerializer(results, many=True)
        return Response(serializer.data)
