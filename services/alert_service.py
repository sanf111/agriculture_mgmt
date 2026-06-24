from database import get_session
from models import AlertRule, AlertLevel

class AlertService:
    @staticmethod
    def create_rule(team_id, target_type, target_id, condition, level):
        session = get_session()
        rule = AlertRule(team_id=team_id, target_type=target_type, target_id=target_id,
                         condition=condition, level=level, active=1)
        session.add(rule)
        session.commit()
        session.close()
        return True, "规则已添加"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        rules = session.query(AlertRule).filter(AlertRule.team_id == team_id).all()
        session.close()
        return rules

    @staticmethod
    def check_alerts(team_id):
        session = get_session()
        rules = session.query(AlertRule).filter(AlertRule.team_id == team_id, AlertRule.active == 1).all()
        session.close()
        return rules

    @staticmethod
    def resolve_alert(rule_id):
        session = get_session()
        rule = session.query(AlertRule).filter(AlertRule.id == rule_id).first()
        if rule:
            rule.active = 0
            session.commit()
        session.close()

    @staticmethod
    def delete_rule(rule_id):
        session = get_session()
        rule = session.query(AlertRule).filter(AlertRule.id == rule_id).first()
        if not rule:
            session.close()
            return False, "规则不存在"
        session.delete(rule)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_rule(rule_id, **kwargs):
        session = get_session()
        rule = session.query(AlertRule).filter(AlertRule.id == rule_id).first()
        if not rule:
            session.close()
            return False, "规则不存在"
        for key, value in kwargs.items():
            if hasattr(rule, key):
                setattr(rule, key, value)
        session.commit()
        session.close()
        return True, "已更新"