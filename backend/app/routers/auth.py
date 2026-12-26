from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenOut, UserOut
from app.services import auth
from app.services.rate_limit import limit_login, limit_register

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=UserOut,
    dependencies=[Depends(limit_register)],
)
def register(body: RegisterRequest, db: Session = Depends(get_db)) -> User:
    try:
        return auth.register_user(db, body.email, body.password)
    except auth.EmailTakenError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None


@router.post("/login", response_model=TokenOut, dependencies=[Depends(limit_login)])
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenOut:
    user = auth.authenticate_user(db, body.email, body.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return TokenOut(access_token=auth.create_access_token(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(auth.get_current_user)) -> User:
    return user
