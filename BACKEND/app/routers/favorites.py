# app/routers/favorites.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, auth, schemas, models
from ..deps import get_db

router = APIRouter(prefix="/favorites", tags=["favorites"])

@router.post("/posts/{post_id}/save")
def save_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    post = crud.get_post(db, post_id)
    if not post or not post.is_active:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    fav = crud.add_favorite(db, user_id=current_user.id, post_id=post_id)
    return {"status": "saved", "favorite_id": fav.id}

@router.post("/posts/{post_id}/unsave")
def unsave_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    crud.remove_favorite(db, user_id=current_user.id, post_id=post_id)
    return {"status": "unsaved"}

@router.get("/me", response_model=list[schemas.PostOut])
def my_favorites(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    favs = crud.list_favorites_for_user(db, current_user.id)
    posts = [f.post for f in favs if f.post and f.post.is_active]
    return posts
