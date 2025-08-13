from typing import List
from fastapi import Depends, FastAPI, HTTPException, Response, status, APIRouter
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schema, utils

router = APIRouter(
    prefix='/users',
    tags=['USERS']
)

@router.post('',status_code=status.HTTP_201_CREATED, response_model=schema.Users_r)
def create_user(users: schema.Users, db: Session = Depends(get_db)):
    users.password = utils.hashed(users.password)
    new_user = models.Users(**users.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get('', response_model=List[schema.Users_r])
def get_user(db: Session = Depends(get_db)):
    user = db.query(models.Users).all()
    return user

@router.get('/{id}', response_model=schema.Users_r)
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
    return user