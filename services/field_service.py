from database import get_session
from models import Field, FieldStatus
from datetime import date

class FieldService:
    @staticmethod
    def add_field(team_id, name, area, location, soil):
        session = get_session()
        if area <= 0:
            session.close()
            return False, "面积必须大于0"
        field = Field(team_id=team_id, name=name, area_mu=area, location=location,
                      soil_type=soil, status=FieldStatus.IDLE)
        session.add(field)
        session.commit()
        session.close()
        return True, "添加成功"

    @staticmethod
    def update_field(fid, **kwargs):
        session = get_session()
        field = session.query(Field).filter(Field.id == fid).first()
        if not field:
            session.close()
            return False, "农田不存在"
        for key, value in kwargs.items():
            if hasattr(field, key):
                setattr(field, key, value)
        session.commit()
        session.close()
        return True, "更新成功"

    @staticmethod
    def get_all_fields(team_id):
        session = get_session()
        fields = session.query(Field).filter(Field.team_id == team_id).all()
        session.close()
        return fields

    @staticmethod
    def change_status(fid, new_status: FieldStatus):
        allowed = {
            FieldStatus.IDLE: [FieldStatus.PLANTED],
            FieldStatus.PLANTED: [FieldStatus.IRRIGATING],
            FieldStatus.IRRIGATING: [FieldStatus.HARVESTING],
            FieldStatus.HARVESTING: [FieldStatus.IDLE],
        }
        session = get_session()
        field = session.query(Field).filter(Field.id == fid).first()
        if not field:
            session.close()
            return False, "农田不存在"
        if new_status not in allowed.get(field.status, []):
            session.close()
            return False, f"不允许从 {field.status.value} 变更为 {new_status.value}"
        field.status = new_status
        if new_status == FieldStatus.PLANTED:
            field.plant_date = date.today()
        session.commit()
        session.close()
        return True, "状态更新成功"

    @staticmethod
    def recommend_crop(fid):
        soil_crop_map = {"壤土": "小麦", "沙土": "花生", "黏土": "水稻", "黑土": "玉米"}
        session = get_session()
        field = session.query(Field).filter(Field.id == fid).first()
        session.close()
        if not field:
            return None
        return soil_crop_map.get(field.soil_type, "大豆")

    @staticmethod
    def delete_field(fid):
        session = get_session()
        field = session.query(Field).filter(Field.id == fid).first()
        if not field:
            session.close()
            return False, "农田不存在"
        session.delete(field)
        session.commit()
        session.close()
        return True, "删除成功"