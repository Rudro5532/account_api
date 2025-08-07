from datetime import datetime,timezone,timedelta
from rest_framework.authentication import BaseAuthentication,get_authorization_header
from rest_framework.exceptions import AuthenticationFailed
import jwt
import os
from .models import User
from dotenv import load_dotenv
load_dotenv()

class JWTauthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = get_authorization_header(request).split()

        if len(auth_header) != 2:
            raise AuthenticationFailed("Issue on authorization header")
        try:
            token = auth_header[1].decode('utf-8')
        except UnicodeDecodeError:
            raise AuthenticationFailed("Invalid token encoding")

        try:
            user_id = decode_access_token(token)
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")
        except Exception as e:
            raise AuthenticationFailed(f"token validation error: {e}")
        return (user, token)        

def create_access_token(id):
    algorithm = "HS256"

    payload = {
        "user_id" : id,
        "iat" : datetime.now(timezone.utc),
        "exp" : datetime.now(timezone.utc) + timedelta(minutes=15)
    }

    secret_key = os.getenv("access_pass")

    token = jwt.encode(payload, secret_key, algorithm=algorithm)
    return token


def create_refresh_token(id):
    algorithm = "HS256"

    payload = {
        "user_id" : id,
        "iat" : datetime.now(timezone.utc),
        "exp" : datetime.now(timezone.utc) + timedelta(days=7)
    }

    secret_key = os.getenv("refresh_pass")

    token = jwt.encode(payload, secret_key, algorithm=algorithm)
    return token


def decode_access_token(token):
    try :
        payload = jwt.decode(token, os.getenv("access_pass"),algorithms="HS256")
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return {"error" : "Token expire"}
    except jwt.InvalidTokenError:
        return {"error" : "Token Invalid"}
    

def decode_refresh_token(token):
    try :
        payload = jwt.decode(token, os.getenv("refresh_pass"),algorithms="HS256")
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return {"error" : "Token expire"}
    except jwt.InvalidTokenError:
        return {"error" : "Token Invalid"}



