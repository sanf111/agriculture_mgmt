import random
import string
from database import get_session
from models import Team, User

class TeamService:
    @staticmethod
    def get_team(team_id):
        session = get_session()
        team = session.query(Team).filter(Team.id == team_id).first()
        session.close()
        return team

    @staticmethod
    def get_team_members(team_id):
        session = get_session()
        members = session.query(User).filter(User.team_id == team_id).all()
        session.close()
        return members

    @staticmethod
    def generate_new_invite_code(team_id):
        session = get_session()
        team = session.query(Team).filter(Team.id == team_id).first()
        if team:
            team.invite_code = ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            session.commit()
        session.close()
        return team.invite_code if team else None

    @staticmethod
    def join_team_with_code(user_id, invite_code):
        session = get_session()
        team = session.query(Team).filter(Team.invite_code == invite_code).first()
        if not team:
            session.close()
            return False, "邀请码无效"
        user = session.query(User).filter(User.id == user_id).first()
        if user.team_id:
            session.close()
            return False, "您已加入团队"
        user.team_id = team.id
        session.commit()
        session.close()
        return True, "加入成功"