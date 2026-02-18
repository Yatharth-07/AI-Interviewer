from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Interview(Base):
    __tablename__ = 'interviews'

    id = Column(Integer, primary_key=True)
    candidate_name = Column(String(100), nullable=True)
    resume_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    questions = relationship("Question", back_populates="interview", cascade="all, delete-orphan")
    answers = relationship("Answer", back_populates="interview", cascade="all, delete-orphan")

class Question(Base):
    __tablename__ = 'questions'

    id = Column(Integer, primary_key=True)
    interview_id = Column(Integer, ForeignKey('interviews.id'))
    text = Column(Text, nullable=False)
    order = Column(Integer, nullable=False)
    
    interview = relationship("Interview", back_populates="questions")

class Answer(Base):
    __tablename__ = 'answers'

    id = Column(Integer, primary_key=True)
    interview_id = Column(Integer, ForeignKey('interviews.id'))
    question_text = Column(Text, nullable=False)
    answer_text = Column(Text, nullable=False)
    scores = Column(JSON, nullable=True)  # Store parsed evaluation scores
    feedback = Column(Text, nullable=True) # Store the text feedback
    created_at = Column(DateTime, default=datetime.utcnow)

    interview = relationship("Interview", back_populates="answers")

def init_db(db_path='sqlite:///interviewer.db'):
    engine = create_engine(db_path)
    Base.metadata.create_all(engine)
    return engine
