from fastapi import Depends, HTTPException, status
import jwt
from datetime import datetime, timedelta
from fastapi.security.oauth2 import OAuth2PasswordBearer
from .config import settings
from . import schema

oauth2_schema = OAuth2PasswordBearer('login')

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

def create_token(data: dict):
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, ALGORITHM)

    return encoded_jwt

def verify_token(token: str, exception):
    try:
        payload = jwt.decode(token,SECRET_KEY,[ALGORITHM])
        id: str = payload.get('user_id')
        if id is None:
            raise exception
        token_data = schema.TokenData(id=id)
    except jwt.PyJWTError:
        raise exception
    return token_data
    
def get_current_user(token: str = Depends(oauth2_schema)):
    exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    return verify_token(token, exception)