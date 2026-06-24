from database import get_session
from models import Personnel

class PersonnelService:
    @staticmethod
    def add_person(team_id, name, position, phone, hire_date):
        session = get_session()
        if not phone.isdigit() or len(phone) < 7:
            session.close()
            return False, "电话格式错误"
        person = Personnel(team_id=team_id, name=name, position=position,
                           phone=phone, hire_date=hire_date)
        session.add(person)
        session.commit()
        session.close()
        return True, "添加成功"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        persons = session.query(Personnel).filter(Personnel.team_id == team_id).all()
        session.close()
        return persons

    @staticmethod
    def delete_person(person_id):
        session = get_session()
        person = session.query(Personnel).filter(Personnel.id == person_id).first()
        if not person:
            session.close()
            return False, "人员不存在"
        session.delete(person)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_person(person_id, **kwargs):
        session = get_session()
        person = session.query(Personnel).filter(Personnel.id == person_id).first()
        if not person:
            session.close()
            return False, "人员不存在"
        for k, v in kwargs.items():
            if hasattr(person, k):
                setattr(person, k, v)
        session.commit()
        session.close()
        return True, "已更新"