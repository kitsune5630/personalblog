from django.contrib.auth.models import User

#from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from core.models import PostsModel, TagsModel, VoteModel

#from core.models import CommentModel

class ProfileAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="user1", password="password1"
        )
        self.post = PostsModel.objects.create(
            title='SetupPost', text='SetupPost'
        )
        self.tag = TagsModel.objects.create(
            name="tag1"
        )

    def test_anonymous_cannot_delete_profile(self):
        url = reverse('profile-details', kwargs={'pk': self.user.profile.pk})
        response = self.client.delete(url)
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED])

    def test_posts_page_open(self):
        url = reverse('posts-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)

    def test_anon_cant_create(self):
        url = reverse('posts-list')
        response = self.client.post(url, {"title": "text1", "text":"text5text5"}, format='json')
        self.assertIn(response.status_code,
            [status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED]
        )

    def test_succesfully_created_post(self):
        self.client.force_authenticate(self.user)
        url = reverse('posts-list')
        before_posts = PostsModel.objects.count()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        response = self.client.post(url, {"title": "text1", "text":"text5text5"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PostsModel.objects.count(), before_posts + 1)

    def test_search(self):
        for i in range(15):
            PostsModel.objects.create(title=f'test{i}', text='test1')

        response = self.client.get(
            reverse('search'),
            {"title": 'Test14', "author": ""}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(response.data)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["title"], "test14")

        response2 = self.client.get(
            reverse('search'), {"title": 'Test'}
        )
        self.assertEqual(response2.data['count'], 15)
        self.assertEqual(len(response2.data['results']), 5)

        results = response2.data['results']
        other_post = PostsModel.objects.get(title='test1')
        results_ids = [item['id'] for item in results]
        self.assertNotIn(self.post.id, results_ids)
        self.assertIn(other_post.id, results_ids)

        post_with_author = PostsModel.objects.create(
            title='AuthorTest', author=self.user, text='asd'
        )
        response3 = self.client.get(
            reverse('search'),
            {"author": "user1"}
        )

        results = response3.data['results']
        result_usernames = [item['author'] for item in results]

        self.assertIn(post_with_author.author.username, result_usernames)
        self.assertEqual(response3.data['count'], 1)

    def test_profile_edit_success(self):
        self.client.force_authenticate(self.user)
        url = reverse('profile-details', kwargs={'pk': self.user.profile.id})
        response2 = self.client.get(url)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)

        other = User.objects.create_user(username="abcde", password='abcde')
        other_profile_before = other.profile.about_self

        response3 = self.client.put(url, {
            "phone_number": "7999",
            "about_self": "new about self information"
        }, format='json')
        self.assertEqual(response3.status_code, status.HTTP_200_OK)

        self.user.profile.refresh_from_db()
        other.profile.refresh_from_db()
        self.assertEqual(self.user.profile.about_self, "new about self information")
        self.assertEqual(other.profile.about_self, other_profile_before)

    def test_profile_cant_edit_other(self):
        other_user = User.objects.create_user(username='abcde12345', password='asdf')
        other_user_about = other_user.profile.about_self
        self.client.force_authenticate(other_user)
        url = reverse('profile-details', kwargs={'pk': self.user.profile.id})
        response = self.client.put(url,
            {'about_self': '1234567890'}, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        other_user.profile.refresh_from_db()
        self.assertEqual(other_user_about, other_user.profile.about_self)

    def test_post_edit_non_self_post_forbidden(self):
        # создаю
        self_post = PostsModel.objects.create(
            title="Test1", author=self.user, text="abcdeabcde"
        )
        other_user = User.objects.create_user(
            username='other', password='other1'
        )
        other_post = PostsModel.objects.create(
            title='Other post', author=other_user, text="wowowwowow"
        )

        # доступ
        url = reverse("posts-detail", kwargs={"pk": other_post.id})
        response_anon = self.client.get(url)
        self.assertEqual(response_anon.status_code, status.HTTP_200_OK)

        # логин
        self.client.force_authenticate(self.user)

        # попытка доступа
        full_other_url = url
        response_other_get = self.client.get(full_other_url)
        self.assertEqual(response_other_get.status_code, status.HTTP_200_OK)
        #  и редактирования чужого
        response_other_put = self.client.put(full_other_url,
            {'title': '111111', 'text':'abcdefghijk'}, format='json'
        )
        self.assertEqual(response_other_put.status_code, status.HTTP_403_FORBIDDEN)

        # попытка доступа
        self_url = reverse("posts-detail", kwargs={"pk": self_post.id})
        response_self_get = self.client.get(self_url)
        self.assertEqual(response_self_get.status_code, status.HTTP_200_OK)
        #  и редактирования чужого
        response_self_put = self.client.put(self_url,
            {'title': '111111', 'text':'abcdefghijk', 'tags': ['tag1'] },
            format='json'
        )
        self.assertEqual(response_self_put.status_code, status.HTTP_200_OK)
        # сравнение с было-стало
        other_post_title = other_post.title
        self_post.refresh_from_db()
        other_post.refresh_from_db()

        self.assertEqual(self_post.tags.count(), 1)
        self.assertEqual(self_post.tags.first().name, 'tag1')
        self.assertEqual(self_post.title, '111111')
        self.assertEqual(other_post.title, other_post_title)

    def test_create_comment(self):
        self.client.force_authenticate(self.user)
        url = reverse("comments-list")
        test_text = 'Lorem Ipsum Test Text'
        other_user = User.objects.create_user(
            username="wronguser", password="password1"
        )
        response = self.client.post(url,
            {'text': test_text, 'post': self.post.slug, 'author': other_user.username},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user_id = response.data['author']
        self.assertNotEqual(other_user.username, user_id)

        comment = self.post.comments.get(text=test_text)
        self.assertEqual(comment.text, test_text)
        self.assertEqual(comment.author, self.user)
        self.assertEqual(self.post.comments.count(), 1)

    def test_incorrect_input(self):
        self.client.force_authenticate(self.user)
        url = reverse('posts-list')
        response = self.client.post(
            url, {'title':'title1', 'text': 'text1'}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_vote_and_repeat_vote(self):
        self.client.force_login(self.user)

        url = reverse('votes')
        response_get = self.client.get(url)
        self.assertEqual(response_get.status_code, status.HTTP_200_OK)
        value1, value_neg1 = VoteModel.L, VoteModel.D

        response1 = self.client.post(url,
            {'post': self.post.slug, 'value': f'{value1}'}, format='json'
        )
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(VoteModel.objects.count(), 1)

        vote = VoteModel.objects.first()
        self.assertEqual(vote.value, value1)
        self.assertEqual(vote.user, self.user)
        self.assertEqual(vote.post, self.post)

        response_same = self.client.post(url,
            {'post': self.post.slug, 'value': f'{value1}'}, format='json'
        )
        self.assertEqual(response_same.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(VoteModel.objects.count(), 0)

        response_1 = self.client.post(url,
            {'post': self.post.slug, 'value': f'{value_neg1}'}, format='json'
        )
        self.assertEqual(response_1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(VoteModel.objects.count(), 1)

        vote = VoteModel.objects.first()
        vote.refresh_from_db()
        self.assertEqual(vote.value, value_neg1)
        self.assertEqual(vote.user, self.user)
        self.assertEqual(vote.post, self.post)

        response_change = self.client.post(url,
            {'post': self.post.slug, 'value': f'{value1}'}, format='json'
        )
        self.assertEqual(response_change.status_code, status.HTTP_200_OK)
        self.assertEqual(VoteModel.objects.count(), 1)

    def test_undefined_pk(self):
        url = reverse('posts-detail', kwargs={'pk': '11111'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # def test_comment_list_queries(self):
    #     from django.db import connection
    #     for i in range(3):
    #         CommentModel.objects.create(author=self.user, post=self.post, text=f"text{i}")
    #     url = reverse("comments-list")
    #     print("URL:", url)
    #     with CaptureQueriesContext(connection) as ctx:
    #         response = self.client.get(reverse("comments-list"))
    #     print("STATUS:", response.status_code)
    #     print(f"QAAAAAAAAAAAA {len(ctx)}")   # ← вот это N
    #     for q in ctx:
    #         print(q["sql"])

    # def test_comment_list_query_count(self):
    #     for i in range(3):
    #         CommentModel.objects.create(author=self.user, post=self.post, text=f"text{i}")
    #     with self.assertNumQueries(2):
    #         response = self.client.get(reverse("comments-list"))

"""
1. Проверка открытия списка (постов)
2. Проверка отказа в создании поста аноном
3. Успешное создание поста пользователем

5. Поиск дал нужные результаты (пустой поиск, поиск с 1 параметром, 2мя, 3мя)
6. Редактирование профиля (права доступа - только владелец)
7. Проверка отказа в редактировании чужого поста (чужой пытается редактировать)
8. Создание комментария
9. Некорректных входных данных.
10. Повторного голосования.
11. Несуществующих slug.

Аноним не может создавать комментарии через API.
Нельзя редактировать чужой комментарий.
Нельзя редактировать чужой комментарий.
После регистрации автоматически создаётся профиль.
Восстановление удалённого профиля через API.

"""
