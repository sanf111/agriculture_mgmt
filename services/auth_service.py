import hashlib
import random
import string
from database import get_session
from models import User, Team, Identity, UserRole

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def generate_invite_code(length=8):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

class AuthService:
    @staticmethod
    def register(username, password, identity, role=UserRole.VIEWER):
        session = get_session()
        if session.query(User).filter(User.username == username).first():
            session.close()
            return False, "用户名已存在"
        team = None
        if identity == Identity.INDIVIDUAL:
            team = Team(name=f"{username}的农场", invite_code=generate_invite_code())
            session.add(team)
            session.flush()
        elif identity == Identity.COMPANY_ADMIN:
            team = Team(name=f"{username}的团队", invite_code=generate_invite_code())
            session.add(team)
            session.flush()

        user = User(username=username, password=hash_password(password),
                    identity=identity, role=role,
                    team_id=team.id if team else None)
        session.add(user)
        if team:
            team.created_by = user.id
        session.commit()
        session.close()
        return True, "注册成功"

    @staticmethod
    def login(username, password):
        session = get_session()
        user = session.query(User).filter(User.username == username).first()
        session.close()
        if not user:
            return None, "用户不存在"
        if user.password != hash_password(password):
            return None, "密码错误"
        return user, "登录成功"

    @staticmethod
    def reset_password(username):
        session = get_session()
        user = session.query(User).filter(User.username == username).first()
        if not user:
            session.close()
            return False, "用户不存在"
        temp_pwd = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(8))
        user.password = hash_password(temp_pwd)
        session.commit()
        session.close()
        return True, temp_pwd