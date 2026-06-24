from database import get_session
from models import IrrigationPlan, Field, FieldStatus
from datetime import datetime

class IrrigationService:
    @staticmethod
    def schedule_irrigation(team_id, field_id, duration_hours, water_amount):
        session = get_session()
        plan = IrrigationPlan(team_id=team_id, field_id=field_id, start_time=datetime.now(),
                              duration_hours=duration_hours, water_amount=water_amount)
        session.add(plan)
        session.commit()
        session.close()
        return True, "计划已生成"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        plans = session.query(IrrigationPlan).filter(IrrigationPlan.team_id == team_id).all()
        session.close()
        return plans

    @staticmethod
    def execute_plan(plan_id):
        session = get_session()
        plan = session.query(IrrigationPlan).filter(IrrigationPlan.id == plan_id).first()
        if not plan or plan.executed:
            session.close()
            return False, "计划不存在或已执行"
        plan.executed = 1
        field = session.query(Field).filter(Field.id == plan.field_id).first()
        if field and field.status == FieldStatus.PLANTED:
            field.status = FieldStatus.IRRIGATING
        session.commit()
        session.close()
        return True, "执行成功"

    @staticmethod
    def delete_plan(plan_id):
        session = get_session()
        plan = session.query(IrrigationPlan).filter(IrrigationPlan.id == plan_id).first()
        if not plan:
            session.close()
            return False, "计划不存在"
        session.delete(plan)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_plan(plan_id, **kwargs):
        session = get_session()
        plan = session.query(IrrigationPlan).filter(IrrigationPlan.id == plan_id).first()
        if not plan:
            session.close()
            return False, "计划不存在"
        for k, v in kwargs.items():
            if hasattr(plan, k):
                setattr(plan, k, v)
        session.commit()
        session.close()
        return True, "已更新"