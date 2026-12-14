from urllib import request

from django.test import TestCase
from django.urls import reverse
from core.models import PostsModel

from rest_framework.test import APITestCase
from rest_framework import status
#from django.urls import reverse
from django.contrib.auth.models import User

class PostsViewTest(TestCase):
    #def setUp - перед каждым тестом
    #def setUpTestData - единожды
    
    
    def setUp(self):
        self.user = User.objects.create_user(username="user1", password="password1")
        self.post = PostsModel.objects.create(title='SetupPost', text='SetupPost')
        

    def test_posts_page_open(self):
        response = self.client.get(reverse('posts'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'pages/posts.html')
        self.assertIn('posts', response.context)

    def test_anon_cant_create(self):
        response = self.client.get(reverse('post_create'))

        self.assertEqual(response.status_code, 302)
        login_url = reverse('login')
        self.assertTrue(response.url.startswith(login_url))
        self.assertIn('next=/post/create/', response.url)

    def test_succesfully_created_post(self):
        self.client.force_login(self.user)
        url = reverse('post_create')
        before_posts = PostsModel.objects.count()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = {"title": "abcde", "text": "abcdeabcdeabcde", "tags": "tag1"}
        response = self.client.post(url, data, follow=False)
        self.assertEqual(response.status_code, status.HTTP_302_FOUND)
        self.assertEqual(PostsModel.objects.count(), before_posts + 1)

    def test_succesfull_registration_and_login(self):
        data = {
            "username": "test_user", 
            "password1": "test_password", 
            "password2": "test_password", 
            "email":"email@email.com"
        }
        before_users = User.objects.count()
        response = self.client.post(reverse("registration"), data)
        self.assertEqual(User.objects.count(), before_users + 1)

        self.client.logout()

        data2 = {
            "username": "test_user",
            "password": "test_password"
        }
        response2 = self.client.post(reverse("login"), data2, follow=False)
        user = User.objects.get(username="test_user")
        self.assertEqual(response2.wsgi_request.user, user)
        self.assertEqual(response2.status_code, 302) 
        self.assertTrue(response2.wsgi_request.user.is_authenticated) 

    def test_search(self):
        for i in range(15):
            PostsModel.objects.create(title=f'test{i}', text='test1')

        response = self.client.get(
            reverse('post_search'), {"title": 'Test14', "author": ""}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(response.context)

        response2 = self.client.get(
            reverse('post_search'), {"title": 'Test'}
        )
        page_obj = response2.context['results']
        self.assertEqual(page_obj.paginator.count, 15)
        self.assertEqual(len(page_obj), 5)
        self.assertEqual(page_obj.paginator.num_pages, 3)

        results = list(response.context['results'])
        self.assertNotIn(self.post, results)
        other_post = PostsModel.objects.get(title='test14')
        self.assertIn(other_post, results)

        post_with_author = PostsModel.objects.create(title='AuthorTest', author=self.user, text='asd')
        response3 = self.client.get(reverse('post_search'), {"author": "user1"})
        results = list(response3.context['results'])
        self.assertIn(post_with_author, results)
        self.assertEqual(response3.context['count_posts'], 1)

    def test_profile_edit_success(self):
        url = reverse('profile_edit')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_302_FOUND)

        other = User.objects.create_user(username="abcde", password='abcde')
        other_profile_before = other.profile.about_self

        self.client.force_login(self.user)

        response = self.client.post(url, {
            "phone_number": "7999",
            "about_self": "new about self information"
            }
        )
        self.assertEqual(response.status_code, status.HTTP_302_FOUND)

        self.user.profile.refresh_from_db()
        other.profile.refresh_from_db()

        self.assertEqual(self.user.profile.about_self, "new about self information")
        self.assertEqual(other.profile.about_self, other_profile_before)

    def test_profile_edit_non_self_profile_forbidden(self):
        self_post = PostsModel.objects.create(title="Test1", author=self.user, text="abcdeabcde")

        other_user = User.objects.create_user(username='other', password='other1')
        other_post = PostsModel.objects.create(title='Other post', author=other_user, text="wowowwowow")
        
        self.client.force_login(self.user)

        full_other_url = reverse("post_edit", kwargs={"slug": other_post.slug})
        response = self.client.get(full_other_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        response_anon = self.client.get(full_other_url)
        self.assertEqual(response_anon.status_code, status.HTTP_302_FOUND)

        self_url = reverse("post_edit", kwargs={"slug": self_post.slug})
        response_self = self.client.get(self_url)
        self.assertEqual(response_self.status_code, status.HTTP_200_OK)

        # self_post_profile = self_post.title
        other_post_profile = other_post.title
        response_self_post = self.client.post(self_url, {
            "title": "abcde",
            "text": "1234567890",
            "tags_input": "tag1"
            }
        )
        self.assertEqual(response_self_post.status_code, status.HTTP_302_FOUND)
        self_post.refresh_from_db()
        other_post.refresh_from_db()

        self.assertEqual(self_post.tags.count(), 1)
        self.assertEqual(self_post.tags.first().name, 'tag1')
        self.assertEqual(self_post.title, 'abcde')
        self.assertEqual(other_post.title, other_post_profile)

        # response11 = self.client.post(full_other_url, {"title": "hacked", "text": "x"})
        # self.assertEqual(response11.status_code, status.HTTP_403_FORBIDDEN)
        # other_post.refresh_from_db()
        # self.assertEqual(other_post.title, other_post_profile)


    def test_create_comment(self):
        ...

    def test_post_edit_self_post(self):
        ...

"""
1. Проверка открытия списка (постов) +
2. Проверка отказа в создании поста аноном (+)
3. Успешное создание поста пользователем +
4. Успешная регистрация + Успешный логин +
5. Поиск дал нужные результаты (пустой поиск, поиск с 1 параметром, 2мя, 3мя) +
6. Редактирование профиля (права доступа - только владелец) +
7. Проверка отказа в редактировании чужого поста (чужой пытается редактировать)
8. Создание комментария 
9. Редактирование своего поста
"""

class ProfileAPITest(APITestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(username="abc", email="abc@abc.com", password="abcde12345")
    
    def test_anonymous_cannot_delete_profile(self):
        url = reverse('profile-details', kwargs={'pk': self.user.profile.pk})
        response = self.client.delete(url)
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED])