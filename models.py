from sqlalchemy import create_engine, Column, BigInteger, Integer, String, Date, DECIMAL, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime

DB_URL = "mysql+pymysql://root:@localhost/school?charset=utf8mb4"
engine = create_engine(DB_URL, echo=True)
Base = declarative_base()


class Student(Base):
    __tablename__ = 'student'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    gender = Column(String(10), nullable=False)
    birthday = Column(Date)
    phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)


class Course(Base):
    __tablename__ = 'course'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    credit = Column(Integer, nullable=False)
    teacher = Column(String(50))


class SC(Base):
    __tablename__ = 'sc'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, ForeignKey('student.id'), nullable=False)
    course_id = Column(BigInteger, ForeignKey('course.id'), nullable=False)
    score = Column(DECIMAL(5, 2))
    semester = Column(String(20))


class User(Base):
    __tablename__ = 'users'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(200), nullable=False)  # 存加密后的密码，不是明文
