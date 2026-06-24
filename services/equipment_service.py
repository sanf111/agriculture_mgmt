from database import get_session
from models import Equipment
from datetime import date, timedelta

class EquipmentService:
    @staticmethod
    def add_equipment(team_id, name, eq_type):
        session = get_session()
        eq = Equipment(team_id=team_id, name=name, eq_type=eq_type, status="正常", last_maintain=date.today())
        session.add(eq)
        session.commit()
        session.close()
        return True, "添加成功"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        equipments = session.query(Equipment).filter(Equipment.team_id == team_id).all()
        session.close()
        return equipments

    @staticmethod
    def maintenance_needed(team_id):
        session = get_session()
        threshold = date.today() - timedelta(days=90)
        equipments = session.query(Equipment).filter(Equipment.team_id == team_id,
                                                     Equipment.last_maintain < threshold).all()
        session.close()
        return equipments

    @staticmethod
    def delete_equipment(eq_id):
        session = get_session()
        eq = session.query(Equipment).filter(Equipment.id == eq_id).first()
        if not eq:
            session.close()
            return False, "设备不存在"
        session.delete(eq)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_equipment(eq_id, **kwargs):
        session = get_session()
        eq = session.query(Equipment).filter(Equipment.id == eq_id).first()
        if not eq:
            session.close()
            return False, "设备不存在"
        for k, v in kwargs.items():
            if hasattr(eq, k):
                setattr(eq, k, v)
        session.commit()
        session.close()
        return True, "已更新"