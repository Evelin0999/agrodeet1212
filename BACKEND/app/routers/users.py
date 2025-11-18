# app/routers/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, crud, auth, models
from ..deps import get_db
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=schemas.UserOut)
def register(user_create: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, user_create.email):
        raise HTTPException(status_code=400, detail="Email ya registrado")
    if crud.get_user_by_username(db, user_create.username):
        raise HTTPException(status_code=400, detail="Username ya en uso")
    user = crud.create_user(db, user_create)
    return user

@router.post("/token", response_model=schemas.Token, summary="Obtener token (form-data: username/email + password)")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    identifier = form_data.username
    user = auth.authenticate_user(db, identifier, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas o usuario inactivo")
    access_token = auth.create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UserOut)
def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    return current_user

@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user

@router.patch("/me", response_model=schemas.UserOut)
def update_my_profile(payload: schemas.UserUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_active_user)):
    data = payload.dict(exclude_unset=True)
    if "username" in data:
        existing = crud.get_user_by_username(db, data["username"])
        if existing and existing.id != current_user.id:
            raise HTTPException(status_code=400, detail="Username ya en uso")
    user = crud.update_user(db, current_user, data)
    return user

# Admin endpoints
@router.post("/{user_id}/disable", response_model=schemas.UserOut)
def admin_disable_user(user_id: int, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin_user)):
    target = crud.get_user(db, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    target = crud.disable_user(db, target)
    return target

@router.get("/", response_model=list[schemas.UserOut])
def list_all_users(skip: int = 0, limit: int = 50, admin: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    return crud.list_users(db, skip=skip, limit=limit)
