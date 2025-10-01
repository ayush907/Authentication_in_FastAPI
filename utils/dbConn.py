from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "mysql+aiomysql://root:ayush%402002dyn%40mite@localhost:3306/FastApi_db"   #@ ko %40 se replace karo.

# Async Engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Async Session Factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()    



# Dependency: Async DB session for Fastapi routes
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# Test Connection Function
async def test_connection():
    try:
        async with engine.connect() as conn:
            await conn.execute("SELECT 1")
        print("database connected successfully...")
    except Exception as e:
        print(f"databse connection error: {str(e)}")