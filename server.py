from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from contextlib import asynccontextmanager
from utils.dbConn import Base, engine, get_db
from models.order import Order
from models.product import Product
from models.user import User
from routes import userRoute
        

# Lifespan function — recommended way in FastAPI to handle startup and shutdown events
# Code before `yield` runs on application startup
# Code after `yield` runs on application shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)  # tables create
        print("✅ Database connected successfully!")
        yield  # <-- ye missing hai, iske bina lifespan properly work nahi karega
    except SQLAlchemyError as e:
        print(f"❌ Database connection failed: {str(e)}")
        yield  # phir bhi yield karna zaroori hai, warna app hang ho sakta hai
    # shutdown ke liye code yaha likh sakte ho agar chahiye


app = FastAPI(lifespan=lifespan)
 

@app.get("/")
async def sample():
    return {"message": "smple route......."}

# registering the routes
app.include_router(userRoute.router)