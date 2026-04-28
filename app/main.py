from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal
from app import models
import random
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta


# ADD PASSWORD HASHING HERE
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password[:72])

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

# JWT CONFIG (also here)
SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=60)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

app = FastAPI()

# Create tables
models.Base.metadata.create_all(bind=engine)

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Home API
@app.get("/")
def home():
    return {"message": "DB Connected 🚀"}

# Register API
@app.post("/register")
def register(email: str, password: str, db: Session = Depends(get_db)):
    user = models.User(
        email=email,
        password=hash_password(password)   # 👈 HERE
    )
    db.add(user)
    db.commit()
    return {"message": "User registered successfully"}

# Add Question API
@app.post("/add-question")
def add_question(subject: str, difficulty: str, question: str, db: Session = Depends(get_db)):
    new_q = models.Question(subject=subject, difficulty=difficulty, question=question)
    db.add(new_q)
    db.commit()
    return {"message": "Question added successfully"}

# ADD THIS HERE (your question API)
@app.get("/questions")
def get_questions(db: Session = Depends(get_db)):
    return db.query(models.Question).all()

# Get questions by subject
@app.get("/questions/{subject}")
def get_by_subject(subject: str, db: Session = Depends(get_db)):
    return db.query(models.Question).filter(models.Question.subject == subject).all()

# Get questions by difficulty
@app.get("/questions/{subject}/{difficulty}")
def get_by_difficulty(subject: str, difficulty: str, db: Session = Depends(get_db)):
    return db.query(models.Question).filter(models.Question.subject == subject, models.Question.difficulty == difficulty).all()

# Get random question
@app.get("/random-question")
def random_question(db: Session = Depends(get_db)):
    questions = db.query(models.Question).all()
    if not questions:
        return {"message": "No questions available"}
    return random.choice(questions)


# Filter questions
@app.get("/filter")
def filter_questions(subject: str = None, difficulty: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Question)

    if subject:
        query = query.filter(models.Question.subject == subject)

    if difficulty:
        query = query.filter(models.Question.difficulty == difficulty)

    return query.all()