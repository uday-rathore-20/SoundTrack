from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from backend import crud
from backend.models.user import User


password_hash = PasswordHash.recommended()


def register_user(
    db: Session,
    username: str,
    email: str,
    password: str,
    full_name: str,
):
    username = username.strip()
    email = email.strip().lower()

    existing_username = (
        db.query(User).filter(User.username == username).first()
    )
    if existing_username:
        raise ValueError("Username already exists")

    existing_email = crud.get_user_by_email(db, email)
    if existing_email:
        raise ValueError("Email already exists")

    hashed_password = password_hash.hash(password)

    return crud.create_user(
        db=db,
        username=username,
        email=email,
        password_hash=hashed_password,
        full_name=full_name.strip(),
    )


def authenticate_user(db: Session, email: str, password: str):
    email = email.strip().lower()
    user = crud.get_user_by_email(db, email)

    if not user:
        return None

    if not password_hash.verify(password, user.password_hash):
        return None

    return user