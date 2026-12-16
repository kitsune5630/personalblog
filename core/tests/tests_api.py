from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import PostsModel, VoteModel, ProfileModel

class ProfileAPITest(APITestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username="user1", password="password1"
        )
        self.post = PostsModel.objects.create(
            title='SetupPost', text='SetupPost'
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
        result_ids = [item['author'] for item in results]
        
        self.assertIn(post_with_author.author.id, result_ids)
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

    def test_profile_edit_non_self_profile_forbidden(self):
        ...

    def test_create_comment(self):
        self.client.force_authenticate(self.user)
        url = reverse("comments-list")
        test_text = 'Lorem Ipsum Test Text'
        other_user = User.objects.create_user(
            username="wronguser", password="password1"
        )
        response = self.client.post(url, 
            {'text': test_text, 'post': self.post.id, 'author': other_user.id}, 
            format='json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user_id = response.data['author']
        self.assertNotEqual(other_user.id, user_id)

        comment = self.post.comments.get(text=test_text)
        self.assertEqual(comment.text, test_text)
        self.assertEqual(comment.author, self.user)
        self.assertEqual(self.post.comments.count(), 1)

    def test_incorrect_input(self):
        ...

    def test_vote_and_repeat_vote(self):
        ...

    def test_undefined_slug(self):
        ...

    def test_registration_with_existed_username(self):
        ...

"""
1. Проверка открытия списка (постов)
2. Проверка отказа в создании поста аноном
3. Успешное создание поста пользователем
4. Успешная регистрация + Успешный логин  ----
5. Поиск дал нужные результаты (пустой поиск, поиск с 1 параметром, 2мя, 3мя)
6. Редактирование профиля (права доступа - только владелец)
7. Проверка отказа в редактировании чужого поста (чужой пытается редактировать)
8. Создание комментария

9. Некорректных входных данных. 
10. Повторного голосования. 
11. Несуществующих slug. 
12. Повторной регистрации с существующим username, 
    если username должен быть уникальным. 
"""