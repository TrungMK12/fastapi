from typing import List
from fastapi import APIRouter, HTTPException, status, FastAPI, Depends, Response
from httpx import post
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from .. import schema, oauth2, models

router = APIRouter(
    prefix='/vote',
    tags=['Vote']
)

@router.get('/get')
def get_total_vote(db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    vote = db.query(models.Posts, func.count(models.Votes.post_id)).join(
            models.Votes, 
            models.Votes.post_id == models.Posts.id,
            isouter=True
        ).group_by(models.Posts.id).all()
    return [
        schema.Vote_r(
            post = post,
            voted = voted
        )
        for post, voted in vote
    ]

@router.get('/get/{id}')
def get_id_vote(id: int, db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    post, vote = db.query(models.Posts, func.count(models.Votes.post_id)).join(
            models.Votes, 
            models.Votes.post_id == models.Posts.id,
            isouter=True
        ).group_by(models.Posts.id).filter(models.Posts.id == id).first()
    return schema.Vote_r(
            post = post,
            voted = vote
        )
    

@router.post('', status_code = status.HTTP_201_CREATED)
def vote(vote: schema.Votes, db: Session = Depends(get_db), user_id = Depends(oauth2.get_current_user)):
    post = db.query(models.Posts).filter(models.Posts.id == vote.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Not Found')
    vote_query = db.query(models.Votes).filter(models.Votes.post_id == vote.post_id, models.Votes.user_id == user_id.id)
    found_vote = vote_query.first()
    if vote.dir == 1:
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Already Vote')
        else:
            new_vote = models.Votes(user_id = user_id.id, post_id = vote.post_id)
            db.add(new_vote)
            db.commit()
            db.refresh(new_vote)
            return new_vote
    elif vote.dir == 0:
        if found_vote:
            db.delete(found_vote)
            db.commit()
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Not Found')


