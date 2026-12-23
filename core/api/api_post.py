from rest_framework import permissions, status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import CommentModel, PostsModel, TagsModel, VoteModel
from core.serializers import CommentSerializer, PostSerializer, TagSerializer, VoteSerializer


class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.author == request.user

class PostViewSet(viewsets.ModelViewSet):
    queryset = (
        PostsModel.objects
            .select_related("author")
            .prefetch_related("tags")
            .order_by("-id")
    )
    serializer_class = PostSerializer
    # permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    # lookup_field = "slug" # ключ по slug, а не id

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            permission_classes = [IsOwnerOrAdmin]
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]

class CommentViewSet(viewsets.ModelViewSet):
    queryset = (
        CommentModel.objects
            .select_related("author", "post")
            .order_by("-id")
    )
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            permission_classes = [IsOwnerOrAdmin]
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class TagsViewSet(viewsets.ModelViewSet):
    queryset = TagsModel.objects.all().prefetch_related("posts").order_by("-id")
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]

class VoteAPIView(APIView):
    serializer_class = VoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        votes = (
            VoteModel.objects
                .filter(user=request.user)
                .select_related("post", "user")
        )

        paginator = PageNumberPagination()
        paginator.page_size = 5
        page = paginator.paginate_queryset(votes, request, view=self)
        self.paginator = paginator

        serializer = VoteSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = VoteSerializer(data=request.data)
        if serializer.is_valid():
            post = serializer.validated_data['post']
            new_value = serializer.validated_data['value']
            if new_value not in (VoteModel.L, VoteModel.D):
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            vote = (
                VoteModel.objects
                .filter(user=request.user, post=post)
                .first()
            )
            if vote and vote.value == new_value:
                vote.delete()
                return Response(status=status.HTTP_204_NO_CONTENT)
            if vote:
                vote.value = new_value
                vote.save(update_fields=['value'])
                return Response(VoteSerializer(vote).data, status=status.HTTP_200_OK)
            else:
                new_vote = VoteModel.objects.create(user=request.user, post=post, value=new_value)
                return Response(VoteSerializer(new_vote).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
