from database import get_session
from models import SaleOrder, PurchaseOrder, HarvestRecord, InventoryItem
from sqlalchemy import func, extract

class ReportService:
    @staticmethod
    def monthly_sales_summary(team_id, year, month):
        session = get_session()
        result = session.query(
            func.sum(SaleOrder.total_amount).label("total"),
            func.count(SaleOrder.id).label("count")
        ).filter(SaleOrder.team_id == team_id,
                 extract('year', SaleOrder.sale_date) == year,
                 extract('month', SaleOrder.sale_date) == month).first()
        session.close()
        return result

    @staticmethod
    def monthly_purchase_summary(team_id, year, month):
        session = get_session()
        result = session.query(
            func.sum(PurchaseOrder.total_amount).label("total"),
            func.count(PurchaseOrder.id).label("count")
        ).filter(PurchaseOrder.team_id == team_id,
                 extract('year', PurchaseOrder.order_date) == year,
                 extract('month', PurchaseOrder.order_date) == month).first()
        session.close()
        return result

    @staticmethod
    def yield_by_crop(team_id):
        session = get_session()
        results = session.query(
            HarvestRecord.crop_name,
            func.sum(HarvestRecord.yield_kg).label("total_yield")
        ).filter(HarvestRecord.team_id == team_id).group_by(HarvestRecord.crop_name).all()
        session.close()
        return results

    @staticmethod
    def inventory_summary(team_id):
        session = get_session()
        total_items = session.query(func.count(InventoryItem.id)).filter(InventoryItem.team_id == team_id).scalar()
        low_stock = session.query(func.count(InventoryItem.id)).filter(
            InventoryItem.team_id == team_id,
            InventoryItem.quantity <= InventoryItem.safety_stock
        ).scalar()
        session.close()
        return total_items, low_stock