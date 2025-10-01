from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from models.user import User
from models.product import Product
from models.order import Order
from utils.dbConn import Base, get_db
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import jwt
from dotenv import load_dotenv
import os

from middlewares.authMiddleware import is_authenticated

load_dotenv()

router = APIRouter(prefix="/user", tags=["User"])

# Password hasher
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

# registering the user(signup)
@router.post("/register")
async def register_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        name = user.name
        email = user.email
        password = user.password

        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            return JSONResponse(
                content={
                    "success": False,
                    "message": "email already registered"
                }, status_code=400
            )
        
        hashed_password = pwd_context.hash(password)

        new_user = User(
            name=name,
            email=email,
            password=hashed_password
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return JSONResponse(
            content={
                "success": True,
                "message": "user registered successfully...",
                "user": {
                    "id": new_user.id,
                    "name": new_user.name,
                    "email": new_user.email
                }
            }, status_code=201
        )
    
    except SQLAlchemyError as e:
        await db.rollback()
        return JSONResponse(
            content={
            "success": False,
            "message": f"Database Error: {str(e)}"
            },
            status_code=400
        )
    
    except Exception as e: 
        return JSONResponse(
            content={
                "success": False,
                "message": str(e)
            }, status_code=500
        )



class UserLogin(BaseModel):
    email: EmailStr
    password: str 

# logging in the user
@router.post("/login")
async def login_user(user: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        email = user.email
        password = user.password

        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()

        if not existing_user:
            return JSONResponse(content={
                "success": False, 
                "message": "user not exist please SignUp first...",
                })
    
        is_verified = pwd_context.verify(password, existing_user.password)

        if not is_verified:
            return JSONResponse(content={
            "success": False,
            "message": "email or password is wrong...."
            })
    
        # creating jwt token
        expire = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")))
        payload = {
            "sub": str(existing_user.id),
            "email": existing_user.email,
            "exp": expire
        }
        token = jwt.encode(payload, os.getenv("SECRET_KEY"), algorithm="HS256")

        response = JSONResponse(content={
            "success": True,
            "message": "Login Successful...",
            "user": {
                "user_id": existing_user.id,
                "email": existing_user.email
                }
            }, status_code=200)

        # set token in HYYPOnly cookie
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")) * 60,
            samesite="none",
            secure=True
        )

        return response

    except Exception as e:
        return JSONResponse(
            content={
                 "success": False,
                 "message": str(e)
                 }, status_code=500
            )

    

@router.get("/me")
async def get_my_profile(
    db: AsyncSession = Depends(get_db),
    user = Depends(is_authenticated)
):
    result = await db.execute(
        select(User).where(User.id == int(user["user_id"]))
    )
    existing_user = result.scalar_one_or_none()

    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "success": True,
        "user": {
            "id": existing_user.id,
            "email": existing_user.email,
            "name": existing_user.name,  # agar hai to
            # aur jo fields tu bhejna chahe
        }
    }

@router.post("/logout")
async def logout_user(response: Response):
    # Remove the JWT token by clearing the cookie
    response = JSONResponse(
        content={
            "success": True,
            "message": "Logged out successfully"
        }
    )

    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="none",
        secure=True
    )

    return response