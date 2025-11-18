# app/routers/likes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, auth, models
from ..deps import get_db

router = APIRouter(prefix="/likes", tags=["likes"])

@router.post("/posts/{post_id}/like")
def like_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    post = crud.get_post(db, post_id)
    if not post or not post.is_active:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    like = crud.like_post(db, user_id=current_user.id, post_id=post_id)
    return {"status": "liked", "like_id": like.id}

@router.post("/posts/{post_id}/unlike")
def unlike_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    crud.unlike_post(db, user_id=current_user.id, post_id=post_id)
    return {"status": "unliked"}
