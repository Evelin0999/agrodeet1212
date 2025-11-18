# app/crud.py
from sqlalchemy.orm import Session
from . import models, auth, schemas
from typing import List, Optional

# USERS
def create_user(db: Session, user_in: schemas.UserCreate, role: str = "user"):
    hashed = auth.get_password_hash(user_in.password)
    db_user = models.User(username=user_in.username, email=user_in.email, hashed_password=hashed, role=role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def list_users(db: Session, skip: int = 0, limit: int = 50):
    return db.query(models.User).offset(skip).limit(limit).all()

def update_user(db: Session, user: models.User, data: dict):
    for k, v in data.items():
        setattr(user, k, v)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def disable_user(db: Session, target_user: models.User):
    target_user.is_active = False
    db.add(target_user)
    db.commit()
    db.refresh(target_user)
    return target_user

# POSTS
def create_post(db: Session, owner_id: int, content: str, image_paths: Optional[List[str]] = None):
    post = models.Post(content=content, owner_id=owner_id)
    db.add(post)
    db.commit()
    db.refresh(post)
    if image_paths:
        for p in image_paths:
            img = models.PostImage(post_id=post.id, path=p)
            db.add(img)
        db.commit()
        db.refresh(post)
    return post

def get_post(db: Session, post_id: int):
    return db.query(models.Post).filter(models.Post.id == post_id).first()

def list_posts(db: Session, skip: int = 0, limit: int = 50, only_active: bool = True):
    q = db.query(models.Post)
    if only_active:
        q = q.filter(models.Post.is_active == True)
    return q.order_by(models.Post.created_at.desc()).offset(skip).limit(limit).all()

def update_post(db: Session, post: models.Post, data: dict):
    for k, v in data.items():
        setattr(post, k, v)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

def soft_delete_post(db: Session, post: models.Post):
    post.is_active = False
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

def hard_delete_post(db: Session, post: models.Post):
    db.delete(post)
    db.commit()
    return None

# COMMENTS
def create_comment(db: Session, author_id: int, post_id: int, content: str):
    comment = models.Comment(content=content, author_id=author_id, post_id=post_id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def list_comments_for_post(db: Session, post_id: int):
    return db.query(models.Comment).filter(models.Comment.post_id == post_id).order_by(models.Comment.created_at.asc()).all()

# LIKES
def like_post(db: Session, user_id: int, post_id: int):
    existing = db.query(models.Like).filter(models.Like.user_id==user_id, models.Like.post_id==post_id).first()
    if existing:
        return existing
    like = models.Like(user_id=user_id, post_id=post_id)
    db.add(like)
    db.commit()
    db.refresh(like)
    return like

def unlike_post(db: Session, user_id: int, post_id: int):
    like = db.query(models.Like).filter(models.Like.user_id==user_id, models.Like.post_id==post_id).first()
    if like:
        db.delete(like)
        db.commit()
    return None

# FAVORITES
def add_favorite(db: Session, user_id: int, post_id: int):
    exist = db.query(models.Favorite).filter(models.Favorite.user_id==user_id, models.Favorite.post_id==post_id).first()
    if exist:
        return exist
    fav = models.Favorite(user_id=user_id, post_id=post_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav

def remove_favorite(db: Session, user_id: int, post_id: int):
    fav = db.query(models.Favorite).filter(models.Favorite.user_id==user_id, models.Favorite.post_id==post_id).first()
    if fav:
        db.delete(fav)
        db.commit()
    return None

def list_favorites_for_user(db: Session, user_id: int):
    return db.query(models.Favorite).filter(models.Favorite.user_id==user_id).all()

# REPORTS
def create_report(db: Session, reporter_id: Optional[int], reported_user_id: int, reason: str, details: Optional[str] = None):
    report = models.Report(reporter_id=reporter_id, reported_user_id=reported_user_id, reason=reason, details=details)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

def list_reports(db: Session, skip: int = 0, limit: int = 100, only_unresolved: bool = False):
    q = db.query(models.Report)
    if only_unresolved:
        q = q.filter(models.Report.resolved == False)
    return q.order_by(models.Report.created_at.desc()).offset(skip).limit(limit).all()

def resolve_report(db: Session, report: models.Report):
    report.resolved = True
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
