from django.contrib.auth.models import User
from django.core.validators import MaxLengthValidator
from django.db import IntegrityError, models, transaction
from django.utils.text import slugify
from transliterate import translit

# {
#     "user": 19,
#     "phone_number": "2",
#     "telegram": "3",
#     "about_self": "4"
# }


# put there for auto html generation plus db generation

class TagsModel(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            latin_name = translit(self.name, language_code="ru", reversed=True)
            base_slug = slugify(latin_name) or 'default_tag'

            slug = base_slug
            counter = 1

            while True:
                self.slug = slug
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)
                except IntegrityError:
                    counter += 1
                    slug = f"{base_slug}-{counter}"

            # while PostsModel.objects.filter(slug=slug).exists():
            #     slug = f"{base_slug}-{counter}"
            #     counter += 1
            # self.slug = slug


            # self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name}"

class PostsModel(models.Model):
    """
    Модель профиля пользователя
    params:
    title - заголовок
    slug - кастом пусть (profile/<custom>/)
    text - текст поста
    created_at - когда создано (автодобавление - сейчас)
    author - (ФК)
    """
    title = models.CharField(max_length=100, unique=False)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    text = models.TextField(validators=[MaxLengthValidator(1000)])
    created_at = models.DateTimeField(auto_now_add=True)
    changed_at = models.DateTimeField(default=None, null=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="posts")
    tags = models.ManyToManyField(TagsModel, related_name="posts", blank=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            latin_title = translit(self.title, language_code="ru", reversed=True)
            base_slug = slugify(latin_title) or 'default_post'

            slug = base_slug
            counter = 1

            while True:
                self.slug = slug
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)
                except IntegrityError:
                    counter += 1
                    slug = f"{base_slug}-{counter}"

            # while PostsModel.objects.filter(slug=slug).exists():
            #     slug = f"{base_slug}-{counter}"
            #     counter += 1
            # self.slug = slug

            # self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        try:
            author_name = self.author.username if self.author else "Anon"
        except User.DoesNotExist:
            author_name = "Anon (deleted)"
        # title = self.title if self.title else "Unknown"
        return f'Пост {self.slug} (id={self.id}) от {author_name}'

class CommentModel(models.Model):
    """
    Модель комментов
    author - автора, post - сам пост по ФК,
    text - просто текст, created_at - дата создания
    __str__:
        показ в админке
    """
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="comments")
    post = models.ForeignKey(PostsModel, on_delete=models.CASCADE, related_name="comments")
    text = models.CharField(max_length=1000, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        try:
            author_name = self.author.username if self.author else "Anon"
        except User.DoesNotExist:
            author_name = "Anon (deleted)"
        post_title = self.post.title if self.post else "Unknown"
        return f"Комментарий от {author_name} к посту {post_title}"

class ProfileModel(models.Model):
    """
    Модель профиля пользователя
    params:
    user - пользователь (1к1)
    slug - кастом пусть (profile/<custom>/)
    phone_number - телефон
    telegram - тг
    about_self - о себе
    """
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name="profile", verbose_name="Профиль"
    )
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    telegram = models.CharField(max_length=20, blank=True, null=True)
    about_self = models.CharField(max_length=1000, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            latin_title = translit(self.user.username, language_code="ru", reversed=True)
            base_slug = slugify(latin_title) or str(self.user.pk)

            slug = base_slug or 'default_profile'
            counter = 1

            while True:
                self.slug = slug
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)
                except IntegrityError:
                    counter += 1
                    slug = f"{base_slug}-{counter}"

            # while ProfileModel.objects.filter(slug=slug).exists():
            #     slug = f"{base_slug}-{counter}"
            #     counter += 1
            # self.slug = slug

            # self.slug = slugify(self.user.username)
        super().save(*args, **kwargs)

    def __str__(self):
        try:
            author_name = self.user.username if self.user else "Anon"
        except User.DoesNotExist:
            author_name = "Anon (deleted)"
        return f'Профиль {author_name}, id = {self.user.id}'

class VoteModel(models.Model):
    L = 1
    D = -1
    FEEDBACK_OPTIONS = (
        (L, 'Like'),
        (D, 'Dislike')
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')
    post = models.ForeignKey(PostsModel, on_delete=models.CASCADE, related_name='votes')
    created_at = models.DateTimeField(auto_now_add=True)
    value = models.SmallIntegerField(choices=FEEDBACK_OPTIONS)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "post"],
                name="unique_user_vote"
            )
        ]
        verbose_name = "Голос"
        verbose_name_plural = "Голоса"
        ordering = ["-created_at"]

    def __str__(self):
        return f'{self.user} -> {self.post_id}'


# class CustomUserModel(AbstractUser):
#     slug = models.SlugField(max_length=100, unique=True, blank=True)
#     phone_number = models.SlugField(max_length=20, blank=True, null=True)

#     def __str__(self):
#         return self.username
