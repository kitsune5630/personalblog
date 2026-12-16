from rest_framework import serializers
from .models import PostsModel, CommentModel, TagsModel, ProfileModel
from django.contrib.auth.models import User

class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostsModel
        fields = ["id", "title", "slug", "text", "author", "created_at"]
        read_only_fields = ['author', 'created_at', "slug"]

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommentModel
        fields = ["id", "post", "author", "text", "created_at"]
        read_only_fields = ["author", "created_at", "slug"]

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = TagsModel
        fields = ["id", "name", "slug", "posts"]
        read_only_fields = ["slug"]

class ProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    user = serializers.PrimaryKeyRelatedField(
        read_only=True
    )
    phone_number = serializers.CharField(
        max_length=20, required=False,
        allow_blank=True, allow_null=True
        )
    telegram = serializers.CharField(
        max_length=20, required=False,
        allow_blank=True, allow_null=True
        )
    about_self = serializers.CharField(
        max_length=100, required=False,
        allow_blank=True, allow_null=True
        )
    slug = serializers.SlugField(read_only=True)

    def create(self, validated_data):
        return ProfileModel.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.phone_number = validated_data.get('phone_number', instance.phone_number)
        instance.telegram = validated_data.get('telegram', instance.telegram)
        instance.about_self = validated_data.get('about_self', instance.about_self)
        instance.save()
        return instance
