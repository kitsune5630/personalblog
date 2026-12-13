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
        #self.user = User.objects.create_user(username="user1", password="password1")
        self.post = PostsModel.objects.create(title='Test', text='Text')
        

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
"""
1. Проверка открытия списка (постов) +
2. Проверка отказа в создании поста аноном (+)
3. Успешное создание поста пользователем +
4. Успешная регистрация + Успешный логин +
5. Поиск дал нужные результаты (пустой поиск, поиск с 1 параметром, 2мя, 3мя)
6. Редактирование профиля (права доступа - только владелец)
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