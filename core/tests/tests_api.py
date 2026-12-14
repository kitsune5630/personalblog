from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User

class ProfileAPITest(APITestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(username="abc", email="abc@abc.com", password="abcde12345")
    
    def test_anonymous_cannot_delete_profile(self):
        url = reverse('profile-details', kwargs={'pk': self.user.profile.pk})
        response = self.client.delete(url)
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED])


        """
1. Проверка открытия списка (постов)
2. Проверка отказа в создании поста аноном
3. Успешное создание поста пользователем
4. Успешная регистрация + Успешный логин 
5. Поиск дал нужные результаты (пустой поиск, поиск с 1 параметром, 2мя, 3мя)
6. Редактирование профиля (права доступа - только владелец)
7. Проверка отказа в редактировании чужого поста (чужой пытается редактировать)
8. Создание комментария
"""