from django.db import serializers
from .models import User
from django.contrib.auth.hashers import make_password ,check_password

class UserRegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password']

    def validate(self,obj):
        email = obj.get('email')
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Email is already in use.")
        return obj

        password = obj.get('password')
        if len(password)<10:
            raise serializers.ValidationError("Password must be at least 10 characters long.")
        return obj

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            password=make_password(validated_data['password']),
            is_active=False
        )
        return user

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = "__all__" 

    def validate(self,data):
        email= data['email']
        password = data['password']
        
        if email and password:
            if not User.objects.filter(email=email,is_active=False).exists():
                raise serializers.ValidationError("Account not verified. Please check your email for verification instructions.")

            if not User.objects.filter(email=email).exists():
                raise serializers.ValidationError("Invalid email or password.")

            savedpassword = User.objects.get(email=email).password
            if not check_password(password, savedpassword):
                raise serializers.ValidationError("Invalid email or password.")

            data['user'] = User.objects.get(email=email)
        else:
            raise serializers.ValidationError("Must include email and password.")

        return data

class UserVerifySerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    token = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = "__all__" 

    def validate(self,data):
        token = data['token']
        user = User.objects.get(token=token)
        try:
            user.token=""
            user.is_active=True
            user.save()
            data['user'] = user
        except User.DoesNotExist:
            try:
                email = data['email']
                user = User.objects.get(email=email,is_active=True)
                data['user'] = user
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid token or email.")
        return data
            
class ForgetpasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = "__all__" 

    def validate(self,data):
        try:
            email = data['email']
            try:
                user = User.objects.get(email=email).exists()
            except User.DoesNotExist:
                raise serializers.ValidationError("Email does not exist.")
            
            user = User.objects.get(email=email,is_active=False).exists()
            if user:
                raise serializers.ValidationError("Account not verified. Please check your email for verification instructions.")  

            token = generate_token(user) 
            user.token = token
            user.save()
            data['user'] = user
            data['token'] = token
        except User.DoesNotExist:
            raise serializers.ValidationError("Email does not exist.")
        return data
            
class ResetpasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = "__all__" 

    def validate(self,data):
        token = data['token']
        try:
            user = User.objects.get(token=token)
            user.password = make_password(data['new_password'])
            user.token=""
            user.save()
            data['user'] = user
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid token.")
        return data