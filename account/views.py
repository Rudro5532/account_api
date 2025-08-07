from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User,Usertoken
from django.contrib.auth.hashers import make_password
from rest_framework.exceptions import AuthenticationFailed
from .authentication import create_access_token,create_refresh_token,decode_access_token,decode_refresh_token
from django.utils import timezone
from datetime import timedelta
from .serializer import RegisterSerializer



class RegistrationView(APIView):
    def post(self,request):
        name = request.data.get("name")
        username = request.data.get("username")
        email = request.data.get("email")
        role = request.data.get("role")
        password = request.data.get("password")
        confirm_password = request.data.get("confirm_password")

        if not all([name,username,email,role,password,confirm_password]):
            return Response({"message":"All fields are required"},status=400)
        
        if len(password) != 6:
            return Response({"message":"Password length numst be menimum 6"},status=400)
        
        if password != confirm_password:
             return Response({"message":"password and confirm password must be same"},status=400)

        
        user = User.objects.create(
            name=name,
            email=email,
            username=username,
            password=make_password(password),
            role=role
        )
        user.save()
        return Response({"message":"Account create successfully"})
        

class LoginView(APIView):
    def post(self,request):
        email = request.data.get("email")
        password = request.data.get("password")

        user = User.objects.filter(email=email).first()

        if user is None:
            raise AuthenticationFailed("Wrong email")
        
        if not user.check_password(password):
            raise AuthenticationFailed("Wrong password")
        
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        

        Usertoken.objects.create(
            user = user,
            token = refresh_token,
            expire_at = timezone.now()+timedelta(days=7)
        )
        response = Response()
        response.set_cookie(key="refresh_token", value=refresh_token, httponly=True)
        response.data = {
            "message" : "Login success !",
            "info" : {
                "name" : user.name,
                "email" : user.email,
                "access_token" : access_token,
                "refresh_token" : refresh_token
            }
        }
        return response
    
        
class LogoutView(APIView):
    def post(self, request):
        refresh_token = request.data.get("refresh_token") or request.COOKIES.get("refresh_token")

        if not refresh_token:
            return Response({"message": "Refresh token not provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        token_obj = Usertoken.objects.filter(token=refresh_token).first()

        if not token_obj:
            return Response({"message": "Already logged out"}, status=status.HTTP_200_OK)
        
        token_obj.delete()

        response = Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
        response.delete_cookie("refresh_token")

        return response




class RefreshView(APIView):
    def post(self,request):
        refresh_token = request.data.get('refresh_token') or request.COOKIES.get('refresh_token')

        if not refresh_token:
            return Response({"message":"Refresh token not provided"}, status=400)
        
        try:
            user_id = decode_refresh_token(refresh_token)
            user = User.objects.get(id=user_id)

            token_obj =Usertoken.objects.filter(
                user = user,
                token = refresh_token,
                expire_at__gt = timezone.now()
            ).first()

            if not token_obj:
                return Response({"Message" : "Invalid token or expired refresh token"}, status=400)
        except User.DoesNotExist:
            return Response({"Message" : "Invalid User!!"}, status=400)
        except Exception as e:
            return Response({'error': f'Invalid token: {str(e)}'}, status=401)
        
        token_obj.delete()

        new_access_token = create_access_token(user.id)
        new_refresh_token = create_refresh_token(user.id)

        Usertoken.objects.create(
            user = user,
            token = new_refresh_token,
            expire_at = timezone.now()+timedelta(days=7)
        )

        response = Response({
            'user' : RegisterSerializer(user).data,
            'access_token' : new_access_token,
            'refresh_token' : new_refresh_token

        })
        response.set_cookie(key="refresh_token", value=new_refresh_token, httponly=True)
        return response 
        


