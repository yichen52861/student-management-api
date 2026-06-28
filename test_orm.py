from models import engine, Student, Course
from sqlalchemy.orm import Session

session = Session(engine)

# ===== 1. 查（SELECT）=====
print("=== 查 ===")
stu = session.query(Student).filter(Student.name == '张三').first()
print(f'查张三: {stu.name}, {stu.gender}, {stu.phone}')

# ===== 2. 增（INSERT）=====
print("\n=== 增 ===")
new_stu = Student(name='ORM测试', gender='男', phone='13800000001')
session.add(new_stu)           # add() = 准备插入
session.commit()               # commit() = 真正写入 MySQL
print(f'新增成功，ID = {new_stu.id}')

# ===== 3. 改（UPDATE）=====
print("\n=== 改 ===")
stu = session.query(Student).filter(Student.name == 'ORM测试').first()
stu.phone = '13800009999'      # 直接改属性
session.commit()               # commit 就写入数据库
print(f'改后电话: {stu.phone}')

# ===== 4. 删（DELETE）=====
print("\n=== 删 ===")
session.delete(stu)            # delete() 标记删除
session.commit()               # commit 真正删掉
print('已删除')

session.close()
