# app/routers/comments.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import schemas, crud, auth, models
from ..deps import get_db

router = APIRouter(prefix="/comments", tags=["comments"])

@router.post("/posts/{post_id}", response_model=schemas.CommentOut)
def create_comment_for_post(post_id: int, comment_in: schemas.CommentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    post = crud.get_post(db, post_id)
    if not post or not post.is_active:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    comment = crud.create_comment(db, author_id=current_user.id, post_id=post_id, content=comment_in.content)
    return comment

@router.get("/posts/{post_id}", response_model=list[schemas.CommentOut])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    return crud.list_comments_for_post(db, post_id)
