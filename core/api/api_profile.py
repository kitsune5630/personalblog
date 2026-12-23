from django.http import Http404
from rest_framework import permissions, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import ProfileModel
from core.serializers import ProfileSerializer


class IsProfileOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.user == request.user

class ProfileListAPIView(APIView):
    """
    API списка профилей

    GET  получения пагинированного списка
    POST создание профиля текущего пользователя, если есть, то 409
    """
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        profiles = (
            ProfileModel.objects
                .select_related("user")
                .order_by("-id")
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
    Детали профиля по pk

    Изменение и удаление - только владелец
    """
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        try:
            obj = ProfileModel.objects.get(pk=pk)
        except ProfileModel.DoesNotExist as exc:
            raise Http404 from exc
        self.check_object_permissions(self.request, obj)
        return obj

    def get_permissions(self):
        if self.request.method == "GET":
            permission_classes = []
        else:
            permission_classes = [IsProfileOwner]
        return [permission() for permission in permission_classes]

    def get(self, request, pk):
        profile = self.get_object(pk)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request, pk):
        profile = self.get_object(pk)
        # if profile.user != request.user:
            # return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = ProfileSerializer(profile, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        profile = self.get_object(pk)
        # if profile.user != request.user:
        #     return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        profile = self.get_object(pk)
        # if profile.user != request.user:
        #     return Response(status=status.HTTP_403_FORBIDDEN)
        profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
