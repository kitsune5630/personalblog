from django.http import Http404
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response 
from core.models import ProfileModel
from core.serializers import ProfileSerializer

class ProfileListAPIView(APIView):
    serializer_class = ProfileSerializer

    def get(self, request):
        profiles = ProfileModel.objects.all()
        serializer = ProfileSerializer(profiles, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProfileDetailAPIView(APIView):
    serializer_class = ProfileSerializer

    def get_object(self, pk):
        try:
            return ProfileModel.objects.get(pk=pk)
        except ProfileModel.DoesNotExist:
            raise Http404

    def get(self, request, pk):
        profile = self.get_object(pk)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request, pk):
        profile = self.get_object(pk)
        serializer = ProfileSerializer
        if profile.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        
        
    def delete(self, request, pk):
        profile = self.get_object(pk)
        if profile.user != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)