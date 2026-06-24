from database import get_session
from models import FarmRecord, RecordStatus

class FarmRecordService:
    @staticmethod
    def add_record(team_id, field_id, operation, operator, record_date, detail):
        session = get_session()
        record = FarmRecord(team_id=team_id, field_id=field_id, operation=operation,
                            operator=operator, record_date=record_date, detail=detail,
                            status=RecordStatus.PENDING)
        session.add(record)
        session.commit()
        session.close()
        return True, "记录提交待审核"

    @staticmethod
    def approve(record_id):
        session = get_session()
        record = session.query(FarmRecord).filter(FarmRecord.id == record_id).first()
        if not record or record.status != RecordStatus.PENDING:
            session.close()
            return False, "状态异常"
        record.status = RecordStatus.APPROVED
        session.commit()
        session.close()
        return True, "已批准"

    @staticmethod
    def complete(record_id):
        session = get_session()
        record = session.query(FarmRecord).filter(FarmRecord.id == record_id).first()
        if not record or record.status != RecordStatus.APPROVED:
            session.close()
            return False, "只能完成已批准记录"
        record.status = RecordStatus.COMPLETED
        session.commit()
        session.close()
        return True, "已完成"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        records = session.query(FarmRecord).filter(FarmRecord.team_id == team_id).all()
        session.close()
        return records

    @staticmethod
    def delete_record(record_id):
        session = get_session()
        record = session.query(FarmRecord).filter(FarmRecord.id == record_id).first()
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
        record = session.query(FarmRecord).filter(FarmRecord.id == record_id).first()
        if not record:
            session.close()
            return False, "记录不存在"
        for key, value in kwargs.items():
            if hasattr(record, key):
                setattr(record, key, value)
        session.commit()
        session.close()
        return True, "已更新"