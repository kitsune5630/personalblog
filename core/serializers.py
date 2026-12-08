from rest_framework import serializers
from .models import PostsModel, CommentModel

class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostsModel
        fields = ["id", "title", "slug", "text", "author", "created_at"]
        read_only_fields = ['author', 'created_at']

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommentModel
        fields = ["id", "post", "author", "text", "created_at"]
        read_only_field = ["author", "created_at", "slug"]