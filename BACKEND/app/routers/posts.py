# app/routers/posts.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os, secrets
from .. import schemas, crud, auth, models
from ..deps import get_db

router = APIRouter(prefix="/posts", tags=["posts"])

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_files(user_id: int, files: List[UploadFile]) -> List[str]:
    paths = []
    for f in files:
        token = secrets.token_hex(8)
        safe_name = f"{user_id}_{token}_{f.filename}"
        full = os.path.join(UPLOAD_DIR, safe_name)
        with open(full, "wb") as out:
            out.write(f.file.read())
        paths.append(f"static/uploads/{safe_name}")
    return paths

@router.post("/", response_model=schemas.PostOut)
def create_post(content: str = Form(...), files: Optional[List[UploadFile]] = File(None),
                db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    image_paths = save_files(current_user.id, files) if files else None
    post = crud.create_post(db, owner_id=current_user.id, content=content, image_paths=image_paths)
    return post

@router.get("/", response_model=List[schemas.PostOut])
def list_posts(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return crud.list_posts(db, skip=skip, limit=limit)

@router.get("/{post_id}", response_model=schemas.PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    p = crud.get_post(db, post_id)
    if not p or not p.is_active:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    return p

@router.patch("/{post_id}", response_model=schemas.PostOut)
def update_post(post_id: int, payload: schemas.PostUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    # owner or admin
    if post.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="No autorizado")
    data = payload.dict(exclude_unset=True)
    post = crud.update_post(db, post, data)
    return post

@router.delete("/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    # Solo dueño o admin puede eliminar; admin puede hard-delete
    if post.owner_id == current_user.id:
        crud.soft_delete_post(db, post)
        return {"status": "deleted", "mode": "soft"}
    elif current_user.role == "admin":
        crud.hard_delete_post(db, post)
        return {"status": "deleted", "mode": "hard (admin)"}
    else:
        raise HTTPException(status_code=403, detail="No autorizado")
