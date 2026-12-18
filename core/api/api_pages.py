from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response 
from core.models import PostsModel
from core.serializers import PostSerializer
from rest_framework.pagination import PageNumberPagination

class SearchAPIView(APIView):
    """
    API для поиска

    GET /api/search/?title=...&author=...&tag=...
    
    Params (все опциональны):
        title - подстрока в заголовоке (поиск вхождения в заголовке)
        author - автор, username
        tag - тег; передать можно несколько, возврат постов с имеющимися
        этими всеми тегами
    Ответ пагинирован
    """
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def get_queryset(self):
        return (
            PostsModel.objects
                .select_related("author", "author__profile")
                .prefetch_related("tags")
                .order_by("id")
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

        paginator = PageNumberPagination()
        paginator.page_size = 5
        page = paginator.paginate_queryset(results, request, view=self)
        self.paginator = paginator   
        serializer = PostSerializer(page, many=True)
        #return Response(serializer.data)
        return paginator.get_paginated_response(serializer.data)
