from database import get_session
from models import PurchaseOrder
from datetime import date

class PurchaseService:
    @staticmethod
    def create_order(team_id, item, qty, price, supplier):
        session = get_session()
        if qty <= 0:
            session.close()
            return False, "数量必须大于0"
        total = round(qty * price, 2)
        order = PurchaseOrder(team_id=team_id, item_name=item, quantity=qty,
                              unit_price=price, supplier=supplier,
                              order_date=date.today(), total_amount=total)
        session.add(order)
        session.commit()
        session.close()
        return True, "采购单创建成功"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        orders = session.query(PurchaseOrder).filter(PurchaseOrder.team_id == team_id).all()
        session.close()
        return orders

    @staticmethod
    def delete_order(order_id):
        session = get_session()
        order = session.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
        if not order:
            session.close()
            return False, "订单不存在"
        session.delete(order)
        session.commit()
        session.close()
        return True, "已删除"

    @staticmethod
    def update_order(order_id, **kwargs):
        session = get_session()
        order = session.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
        if not order:
            session.close()
            return False, "订单不存在"
        for key, value in kwargs.items():
            if hasattr(order, key):
                setattr(order, key, value)
        if 'quantity' in kwargs or 'unit_price' in kwargs:
            order.total_amount = round(order.quantity * order.unit_price, 2)
        session.commit()
        session.close()
        return True, "已更新"