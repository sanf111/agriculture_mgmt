from database import get_session
from models import HarvestRecord, Field, FieldStatus
from datetime import date

class HarvestService:
    @staticmethod
    def record_harvest(team_id, field_id, crop_name, yield_kg, quality):
        session = get_session()
        record = HarvestRecord(team_id=team_id, field_id=field_id, crop_name=crop_name,
                               yield_kg=yield_kg, harvest_date=date.today(), quality=quality)
        session.add(record)
        field = session.query(Field).filter(Field.id == field_id).first()
        if field:
            field.status = FieldStatus.IDLE
            field.current_crop = None
        session.commit()
        session.close()
        return True, "记录已保存"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        records = session.query(HarvestRecord).filter(HarvestRecord.team_id == team_id).all()
        session.close()
        return records

    @staticmethod
    def delete_record(record_id):
        session = get_session()
        record = session.query(HarvestRecord).filter(HarvestRecord.id == record_id).first()
        if not record:
            session.close()
            return False, "记录不存在"
        session.delete(record)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_record(record_id, **kwargs):
        session = get_session()
        record = session.query(HarvestRecord).filter(HarvestRecord.id == record_id).first()
        if not record:
            session.close()
            return False, "记录不存在"
        for k, v in kwargs.items():
            if hasattr(record, k):
                setattr(record, k, v)
        session.commit()
        session.close()
        return True, "已更新"