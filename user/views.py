from serializers import (UserRegisterSerializer, UserLoginSerializer,UserVerifySerializer,
ForgetpasswordSerializer,ResetpasswordSerializer)
from rest_framework import status, viewsets
class UserRegisterView(viewsets.ViewSet):
    context={}
    def register(self,request):
        serializer = UserRegisterSerializer(data=request.data)
        if not serializer.is_valid():
            context['errors'] = serializer.errors
            context['status'] = True
            context['message'] = "Registration failed"
            return Response(context, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        context['status'] = True
        context['message'] = "Registration successful"
        return Response(context, status=status.HTTP_201_CREATED)