from django.contrib import admin

from .models import CommentModel, PostsModel, ProfileModel

# Register your models here.

admin.site.register(PostsModel)
admin.site.register(CommentModel)
admin.site.register(ProfileModel)
