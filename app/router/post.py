from fastapi import Depends, HTTPException, Response, status, APIRouter
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import models, schema, oauth2   

router = APIRouter(
    prefix='/posts',
    tags=['POSTS']
)

@router.get('', response_model=List[schema.Post_r])
def get_post(db: Session = Depends(get_db), limit: int = 10, skip: int = 0, search: Optional[str] = ''):
    post = db.query(models.Posts).filter(models.Posts.title.contains(search)).limit(limit).offset(skip).all()
    return post    

@router.post('',status_code=status.HTTP_201_CREATED, response_model=schema.Post_r)
def create_post(post: schema.Post, db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    new_post = models.Posts(owner_id=user_id.id,**post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.get('/{id}', response_model=schema.Post_r)
def get_post(id: int, db: Session = Depends(get_db)):
    post = db.query(models.Posts).filter(models.Posts.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
    return post

@router.delete('/{id}')
def delete_post(id: int, db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    post_query = db.query(models.Posts).filter(models.Posts.id == id)
    if not post_query.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
    if post_query.first().owner_id != user_id.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='FORBIDDEN')
    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.put('/{id}')
def update_post(id: int, post: schema.Post, db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    post_query = db.query(models.Posts).filter(models.Posts.id == id)
    if not post_query.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
    if post_query.first().owner_id != user_id.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='FORBIDDEN')
    post_query.update(post.dict(),synchronize_session=False)
    db.commit()
    return {'data': post_query.first()}



# """""""""""""""""""PSYCOPG2 FULL SQL"""""""""""""""""""
# try:
#     conn = psycopg2.connect(host='localhost',database='local',user='postgres',password='test123',cursor_factory=RealDictCursor)
#     cursor = conn.cursor()
#     print('COnnect Successfull')
# except Exception as error:
#     print('Failed')
#     print('Error:',error) 

# @app.get('/post')
# def get_post():
#     cursor.execute('SELECT * FROM posts')
#     posts = cursor.fetchall()
#     return {'data': posts}

# @app.post('/post',status_code=status.HTTP_201_CREATED)
# def create_post(post: Post):
#     cursor.execute('INSERT INTO posts (title,content,published) VALUES (%s,%s,%s) RETURNING *',(post.title,post.content,post.published))
#     new_post = cursor.fetchone()
#     conn.commit()
#     return {'data': new_post}

# @app.get('/post/{id}')
# def get_1_post(id: int):
#     cursor.execute('SELECT * FROM posts WHERE id = %s',(str(id)))
#     one_post = cursor.fetchone()
#     if not one_post:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="NOT FOUND")
#     return {'data': one_post}

# @app.delete('/post/{id}',status_code=status.HTTP_204_NO_CONTENT)
# def delete_post(id: int):
#     cursor.execute('DELETE FROM posts WHERE id = %s RETURNING *',(str(id)))
#     deleted_post = cursor.fetchone()
#     conn.commit()
#     if not deleted_post:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
#     return Response(status_code=status.HTTP_204_NO_CONTENT)

# @app.put('/post/{id}')
# def update_post(id: int,post: Post):
#     cursor.execute('UPDATE posts SET title=%s,content=%s,published=%s WHERE id=%s RETURNING *',(post.title,post.content,post.published,str(id)))
#     updated_post = cursor.fetchone()
#     conn.commit()
#     if not updated_post:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='NOT FOUND')
#     return {'data':updated_post}