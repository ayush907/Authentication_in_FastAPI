from utils.dbConn import Base
from sqlalchemy import Column, Integer, String, Float, ForeignKey

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))