from django.http import Http404
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response 
from core.models import ProfileModel
from core.serializers import ProfileSerializer
from rest_framework.pagination import PageNumberPagination

class ProfileListAPIView(APIView):
    """
    API списка апрофилей
    
    get(): получения списка всех профилей
    post(): создание профиля текущего пользователя (если по какой-то причине отсутствует)
    """
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        profiles = (
            ProfileModel.objects.all()
        )

        paginator = PageNumberPagination()
        paginator.page_size = 5
        page = paginator.paginate_queryset(profiles, request, view=self)
        self.paginator = paginator   
        serializer = ProfileSerializer(page, many=True)
        #return Response(serializer.data)
        return paginator.get_paginated_response(serializer.data)
        # serializer = ProfileSerializer(profiles, many=True)
        # return Response(serializer.data)

    def post(self, request):
        serializer = ProfileSerializer(data=request.data)
        if serializer.is_valid():
            profile, created = ProfileModel.objects.get_or_create(
                user=request.user, 
                defaults={
                    # "phone_number": serializer.validated_data["phone_number"],
                    # "telegram":serializer.validated_data["telegram"], 
                    # "about_self":serializer.validated_data["about_self"],
                    "phone_number": serializer.validated_data.get("phone_number"),
                    "telegram":serializer.validated_data.get("telegram"), 
                    "about_self":serializer.validated_data.get("about_self"),
                }
            )
            if not created:
                return Response(
                    {"error": "Profile for this user already exists"}, 
                    status=status.HTTP_409_CONFLICT
                )
            return Response(ProfileSerializer(profile).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProfileDetailAPIView(APIView):
    """
    API для каждого профиля
    get_object(): получение объекта, если существует
    get(): GET запрос на получение обхекта
    put(): PUT запрос обновления всего объекта
    patch(): PATCH запрос на частичное
    delete(): удаление объекта (пока доступно самому юзеру)

    """
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        try:
            return ProfileModel.objects.get(pk=pk)
        except ProfileModel.DoesNotExist:
            raise Http404

    # def get_permissions(self):
    #     if self.request.method == "GET":
    #         return [IsAuthenticated()]
    #     return [IsAuthenticatedOrReadOnly()]
    
    def get(self, request, pk):
        profile = self.get_object(pk)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request, pk):
        profile = self.get_object(pk)
        if profile.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = ProfileSerializer(profile, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        profile = self.get_object(pk)
        if profile.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        profile = self.get_object(pk)
        if profile.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)