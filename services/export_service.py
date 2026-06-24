import csv
import os
from datetime import date
from database import get_session
from models import Field, CropCatalog, InventoryItem, SaleOrder, PurchaseOrder, HarvestRecord, FarmRecord, Personnel, Equipment

class ExportService:
    @staticmethod
    def _write_csv(filepath, headers, rows):
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        return filepath

    @staticmethod
    def export_fields(team_id, base_dir):
        session = get_session()
        fields = session.query(Field).filter(Field.team_id == team_id).all()
        session.close()
        rows = [[f.id, f.name, f.area_mu, f.location or "", f.soil_type or "",
                 f.status.value if f.status else "", f.current_crop or "",
                 str(f.plant_date) if f.plant_date else ""] for f in fields]
        return ExportService._write_csv(
            os.path.join(base_dir, f"农田数据_{date.today()}.csv"),
            ["ID","名称","面积(亩)","位置","土壤","状态","当前作物","种植日期"], rows)

    @staticmethod
    def export_inventory(team_id, base_dir):
        session = get_session()
        items = session.query(InventoryItem).filter(InventoryItem.team_id == team_id).all()
        session.close()
        rows = [[i.id, i.item_name, i.category, i.quantity, i.unit, i.safety_stock] for i in items]
        return ExportService._write_csv(
            os.path.join(base_dir, f"库存数据_{date.today()}.csv"),
            ["ID","物品名称","类别","数量","单位","安全库存"], rows)

    @staticmethod
    def export_sales(team_id, base_dir):
        session = get_session()
        orders = session.query(SaleOrder).filter(SaleOrder.team_id == team_id).all()
        session.close()
        rows = [[o.id, o.crop_name, o.quantity_kg, o.unit_price, o.buyer,
                 str(o.sale_date), o.total_amount] for o in orders]
        return ExportService._write_csv(
            os.path.join(base_dir, f"销售数据_{date.today()}.csv"),
            ["ID","作物","数量(kg)","单价","买方","日期","总金额"], rows)

    @staticmethod
    def export_purchases(team_id, base_dir):
        session = get_session()
        orders = session.query(PurchaseOrder).filter(PurchaseOrder.team_id == team_id).all()
        session.close()
        rows = [[o.id, o.item_name, o.quantity, o.unit_price, o.supplier,
                 str(o.order_date), o.total_amount] for o in orders]
        return ExportService._write_csv(
            os.path.join(base_dir, f"采购数据_{date.today()}.csv"),
            ["ID","物品","数量","单价","供应商","日期","总金额"], rows)

    @staticmethod
    def export_harvests(team_id, base_dir):
        session = get_session()
        records = session.query(HarvestRecord).filter(HarvestRecord.team_id == team_id).all()
        session.close()
        rows = [[r.id, r.field_id, r.crop_name, r.yield_kg, str(r.harvest_date), r.quality] for r in records]
        return ExportService._write_csv(
            os.path.join(base_dir, f"收获数据_{date.today()}.csv"),
            ["ID","农田ID","作物","产量(kg)","日期","品质"], rows)
