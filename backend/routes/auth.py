from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.auth import UserRegister, UserLogin, UserResponse
from backend.services import auth_service
from backend import crud

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        return auth_service.register_user(
            db=db,
            username=data.username,
            email=data.email,
            password=data.password,
            full_name=data.full_name,
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Username or email already exists")


@router.post("/login")
def login(data: UserLogin, request: Request, db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, data.email, data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return {"message": "Login successful"}


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logout successful"}


@router.get("/me", response_model=UserResponse)
def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    user = crud.get_user_by_id(db, user_id)

    if not user:
        request.session.clear()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    return user