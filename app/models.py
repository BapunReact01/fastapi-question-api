from sqlalchemy import Column, Integer, String
from app.database import Base
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(100))
    difficulty = Column(String(50))
    question = Column(String(500))

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True)
    password = Column(String(200))