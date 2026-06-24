from database import get_session
from models import InventoryItem, AlertLevel, AlertRule

class InventoryService:
    @staticmethod
    def add_item(team_id, name, category, quantity, unit, safety_stock):
        session = get_session()
        if quantity < 0:
            session.close()
            return False, "数量不能为负"
        item = InventoryItem(team_id=team_id, item_name=name, category=category,
                             quantity=quantity, unit=unit, safety_stock=safety_stock)
        session.add(item)
        session.commit()
        session.close()
        return True, "添加成功"

    @staticmethod
    def adjust_stock(item_id, delta):
        session = get_session()
        item = session.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            session.close()
            return False, "物品不存在"
        new_qty = item.quantity + delta
        if new_qty < 0:
            session.close()
            return False, "库存不足"
        item.quantity = new_qty
        if new_qty <= item.safety_stock:
            rule = AlertRule(team_id=item.team_id, target_type="库存", target_id=item_id,
                             condition=f"库存低于安全库存({new_qty}<={item.safety_stock})",
                             level=AlertLevel.WARNING)
            session.add(rule)
        session.commit()
        session.close()
        return True, f"操作成功，当前库存: {new_qty}"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        items = session.query(InventoryItem).filter(InventoryItem.team_id == team_id).all()
        session.close()
        return items

    @staticmethod
    def calculate_replenish(team_id):
        session = get_session()
        items = session.query(InventoryItem).filter(InventoryItem.team_id == team_id).all()
        session.close()
        suggestions = []
        for item in items:
            if item.quantity <= item.safety_stock:
                suggest_qty = round(item.safety_stock * 1.5 - item.quantity, 1)
                suggestions.append((item.item_name, max(suggest_qty, 10)))
        return suggestions

    @staticmethod
    def delete_item(item_id):
        session = get_session()
        item = session.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            session.close()
            return False, "物品不存在"
        session.delete(item)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_item(item_id, **kwargs):
        session = get_session()
        item = session.query(InventoryItem).filter(InventoryItem.id == item_id).first()
        if not item:
            session.close()
            return False, "物品不存在"
        for key, value in kwargs.items():
            if hasattr(item, key):
                setattr(item, key, value)
        session.commit()
        session.close()
        return True, "已更新"