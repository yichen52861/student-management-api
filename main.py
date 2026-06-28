from http.client import responses

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from deps import get_session
from schemas import StudentCreate, UserRegister, UserLogin, TokenResponse
from models import Student, User
from sqlalchemy.orm import Session
from auth import hash_password, verify_password, create_token, get_current_user
from fastapi.responses import JSONResponse
from fastapi import Request
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_methods=["*"],  # 允许所有 HTTP 方法
    allow_headers=["*"],  # 允许所有请求头
)

# @app.middleware("http")
# async def timer_middleware(request:Request,call_next):
#     start=time.time()
#     response=await call_next(request)
#     elapsed=(time.time()-start)*1000
#     print(f"请求{request.method} {request.url.path} 耗时{elapsed:.1f}ms")
#     return response

@app.middleware("http")
async def timer_middleware(request: Request, call_next):
    """记录每个请求的耗时"""
    start = time.time()  # ① 请求来：记下当前时间
    response = await call_next(request)  # ② 交给后面的路由处理
    elapsed = (time.time() - start) * 1000  # ③ 请求结束：算耗时
    print(f"请求 {request.method} {request.url.path} 耗时 {elapsed:.1f}ms")
    return response  # ④ 返回响应



@app.get("/")
def root():
    return {"message": "学生管理系统 API — ORM 版"}


# ===== 1. 查单个学生（路径参数）=====
@app.get("/student/{name}")
def get_student(name: str, session: Session = Depends(get_session)):
    stu = session.query(Student).filter(Student.name == name).first()
    if not stu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"学生'{name}'不存在"
        )
        # return {"error": f"学生 '{name}' 不存在"}

    return {
        "id": stu.id,
        "name": stu.name,
        "gender": stu.gender,
        "birthday": str(stu.birthday) if stu.birthday else None,
        "phone": stu.phone
    }


# ===== 2. 查学生列表（查询参数）=====
@app.get("/students")
def list_students(
    gender: str = None,
    page: int = 1,
    size: int = 10,
    session: Session = Depends(get_session)
):
    q = session.query(Student)
    if gender:
        q = q.filter(Student.gender == gender)
    students = q.offset((page - 1) * size).limit(size).all()
    return {"count": len(students), "page": page, "data": students}


# ===== 3. 新增学生（请求体 + Pydantic）=====
@app.post("/student")
def create_student(data: StudentCreate, session: Session = Depends(get_session)):
    stu = Student(
        name=data.name,
        gender=data.gender,
        birthday=data.birthday,
        phone=data.phone
    )
    session.add(stu)
    session.commit()
    return {"message": "创建成功", "id": stu.id}


# ===== 4. 更新学生 =====
@app.put("/student/{student_id}")
def update_student(student_id: int, data: StudentCreate, session: Session = Depends(get_session)):
    stu = session.query(Student).filter(Student.id == student_id).first()
    if not stu:
        return {"error": f"学生 id={student_id} 不存在"}
    stu.name = data.name
    stu.gender = data.gender
    stu.birthday = data.birthday
    stu.phone = data.phone
    session.commit()
    return {"message": "更新成功", "id": student_id}


# ===== 5. 删除学生 =====
@app.delete("/student/{student_id}")
def delete_student(student_id: int, session: Session = Depends(get_session)):
    stu = session.query(Student).filter(Student.id == student_id).first()
    if not stu:
        return {"error": f"学生 id={student_id} 不存在"}
    session.delete(stu)
    session.commit()
    return {"message": f"学生 id={student_id} 已删除"}


# ===== 6. 注册 =====
@app.post("/register")
def register(data: UserRegister, session: Session = Depends(get_session)):
    # 检查用户名是否被占用
    existing = session.query(User).filter(User.username == data.username).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    # 创建用户，密码加密存储
    user = User(username=data.username, password=hash_password(data.password))
    session.add(user)
    session.commit()
    return {"message": "注册成功", "id": user.id}


# ===== 7. 登录（支持表单和 JSON 两种方式）=====
@app.post("/login", response_model=TokenResponse)
def login(data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = create_token(user.id)
    return {"access_token": token, "token_type": "bearer"}


# ===== 8. 受保护接口：查看当前登录的用户信息 =====
@app.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "username": current_user.username}

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
  """统一 HTTP 异常的返回格式"""
  return JSONResponse(
      status_code=exc.status_code,
      content={
          "success": False,
          "status_code": exc.status_code,
          "message": exc.detail
      }
  )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
  """兜底——捕获所有意料之外的错误"""
  return JSONResponse(
      status_code=500,
      content={
          "success": False,
          "status_code": 500,
          "message": "服务器内部错误"
      }
  )
