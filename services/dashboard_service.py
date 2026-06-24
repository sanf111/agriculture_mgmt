from database import get_session
from models import Field, CropCatalog, InventoryItem, SaleOrder, PurchaseOrder, AlertRule, Equipment, Personnel, FarmRecord, HarvestRecord
from sqlalchemy import func, extract
from datetime import date, timedelta

class DashboardService:
    @staticmethod
    def get_overview(team_id):
        session = get_session()
        today = date.today()
        month_start = today.replace(day=1)

        field_count = session.query(func.count(Field.id)).filter(Field.team_id == team_id).scalar() or 0
        crop_count = session.query(func.count(CropCatalog.id)).filter(CropCatalog.team_id == team_id).scalar() or 0
        inventory_count = session.query(func.count(InventoryItem.id)).filter(InventoryItem.team_id == team_id).scalar() or 0
        equip_count = session.query(func.count(Equipment.id)).filter(Equipment.team_id == team_id).scalar() or 0
        person_count = session.query(func.count(Personnel.id)).filter(Personnel.team_id == team_id).scalar() or 0

        active_alerts = session.query(func.count(AlertRule.id)).filter(
            AlertRule.team_id == team_id, AlertRule.active == 1
        ).scalar() or 0

        low_stock = session.query(func.count(InventoryItem.id)).filter(
            InventoryItem.team_id == team_id,
            InventoryItem.quantity <= InventoryItem.safety_stock
        ).scalar() or 0

        month_sales = session.query(func.coalesce(func.sum(SaleOrder.total_amount), 0)).filter(
            SaleOrder.team_id == team_id,
            extract('year', SaleOrder.sale_date) == today.year,
            extract('month', SaleOrder.sale_date) == today.month
        ).scalar() or 0

        month_sales_count = session.query(func.count(SaleOrder.id)).filter(
            SaleOrder.team_id == team_id,
            extract('year', SaleOrder.sale_date) == today.year,
            extract('month', SaleOrder.sale_date) == today.month
        ).scalar() or 0

        month_purchases = session.query(func.coalesce(func.sum(PurchaseOrder.total_amount), 0)).filter(
            PurchaseOrder.team_id == team_id,
            extract('year', PurchaseOrder.order_date) == today.year,
            extract('month', PurchaseOrder.order_date) == today.month
        ).scalar() or 0

        total_harvest = session.query(func.coalesce(func.sum(HarvestRecord.yield_kg), 0)).filter(
            HarvestRecord.team_id == team_id
        ).scalar() or 0

        recent_records = session.query(FarmRecord).filter(
            FarmRecord.team_id == team_id
        ).order_by(FarmRecord.id.desc()).limit(8).all()

        session.close()

        return {
            "field_count": field_count,
            "crop_count": crop_count,
            "inventory_count": inventory_count,
            "equip_count": equip_count,
            "person_count": person_count,
            "active_alerts": active_alerts,
            "low_stock": low_stock,
            "month_sales": round(month_sales, 2),
            "month_sales_count": month_sales_count,
            "month_purchases": round(month_purchases, 2),
            "total_harvest": round(total_harvest, 1),
            "recent_records": recent_records,
            "today": today,
        }
