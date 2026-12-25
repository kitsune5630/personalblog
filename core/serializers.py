from rest_framework import serializers

from .models import CommentModel, PostsModel, ProfileModel, TagsModel, VoteModel


class PostSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field="username", read_only=True
    )
    author_id = serializers.PrimaryKeyRelatedField(
        source="author", read_only=True
    )
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field="name",
        queryset=TagsModel.objects.all(),
        required=False
    )
    text = serializers.CharField(min_length=10)

    class Meta:
        model = PostsModel
        fields = ["id", "title", "slug", "text", "author", "author_id", "tags", "created_at"]
        read_only_fields = ['author', 'created_at', "slug"]

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field="username", read_only=True
    )
    author_id = serializers.PrimaryKeyRelatedField(
        source="author", read_only=True
    )
    post = serializers.SlugRelatedField(
        slug_field="slug", queryset=PostsModel.objects.select_related("author")
    )
    post_id = serializers.PrimaryKeyRelatedField(
        source='post', read_only=True
    )
    class Meta:
        model = CommentModel
        fields = ["id", "post", "post_id", "author", "author_id", "text", "created_at"]
        read_only_fields = ["author", "created_at"]

class TagSerializer(serializers.ModelSerializer):
    posts = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=PostsModel.objects.select_related("author"),
        many=True
    )
    post_id = serializers.PrimaryKeyRelatedField(
        source='post', read_only=True
    )
    # required=False
    class Meta:
        model = TagsModel
        fields = ["id", "name", "slug", "posts", "post_id"]
        read_only_fields = ["slug"]

class ProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    user = serializers.SlugRelatedField(
        slug_field="username", read_only=True
    )
    user_id = serializers.PrimaryKeyRelatedField(
        source="user", read_only=True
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
        max_length=1000, required=False,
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

class VoteSerializer(serializers.ModelSerializer):
    user = serializers.SlugRelatedField(
        slug_field="username", read_only=True
    )
    user_id = serializers.PrimaryKeyRelatedField(
        source="user", read_only=True
    )
    post = serializers.SlugRelatedField(
        slug_field="slug", queryset=PostsModel.objects.select_related("author")
    )
    post_id = serializers.PrimaryKeyRelatedField(
        source='post', read_only=True
    )

    class Meta:
        model = VoteModel
        fields = ['id', 'user', 'user_id', 'post', 'post_id', 'created_at', 'value']
        read_only_fields = ['user', 'created_at']
