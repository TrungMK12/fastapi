from fastapi import Depends, HTTPException, APIRouter, status
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from ..database import get_db
from .. import schema, models, utils, oauth2

router = APIRouter()
@router.post('/login', response_model=schema.Token)
def user_login(userlogin: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.email == userlogin.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='FORBIDDEN')
    if not utils.verified(userlogin.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='FORBIDDEN')
    access_token = oauth2.create_token({'user_id':user.id})
    return {'access_token': access_token, 'token_type': 'bearer'}