from database import get_session
from models import SaleOrder
from datetime import date

class SalesService:
    @staticmethod
    def create_order(team_id, crop_name, quantity, unit_price, buyer):
        session = get_session()
        if quantity <= 0 or unit_price <= 0:
            session.close()
            return False, "数量和单价必须为正数"
        total = round(quantity * unit_price, 2)
        order = SaleOrder(team_id=team_id, crop_name=crop_name, quantity_kg=quantity,
                          unit_price=unit_price, buyer=buyer, sale_date=date.today(),
                          total_amount=total)
        session.add(order)
        session.commit()
        session.close()
        return True, "销售单创建成功"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        orders = session.query(SaleOrder).filter(SaleOrder.team_id == team_id).all()
        session.close()
        return orders

    @staticmethod
    def delete_order(order_id):
        session = get_session()
        order = session.query(SaleOrder).filter(SaleOrder.id == order_id).first()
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
        order = session.query(SaleOrder).filter(SaleOrder.id == order_id).first()
        if not order:
            session.close()
            return False, "订单不存在"
        for key, value in kwargs.items():
            if hasattr(order, key):
                setattr(order, key, value)
        if 'quantity_kg' in kwargs or 'unit_price' in kwargs:
            order.total_amount = round(order.quantity_kg * order.unit_price, 2)
        session.commit()
        session.close()
        return True, "已更新"