from database import get_session
from models import CropCatalog

class CropService:
    @staticmethod
    def add_crop(team_id, name, growth_days, season, min_temp, max_temp):
        session = get_session()
        existing = session.query(CropCatalog).filter(
            CropCatalog.team_id == team_id, CropCatalog.name == name).first()
        if existing:
            session.close()
            return False, "作物已存在"
        if growth_days <= 0:
            session.close()
            return False, "生长天数必须大于0"
        crop = CropCatalog(team_id=team_id, name=name, growth_days=growth_days,
                           season=season, min_temp=min_temp, max_temp=max_temp)
        session.add(crop)
        session.commit()
        session.close()
        return True, "添加成功"

    @staticmethod
    def get_all(team_id):
        session = get_session()
        crops = session.query(CropCatalog).filter(CropCatalog.team_id == team_id).all()
        session.close()
        return crops

    @staticmethod
    def estimate_harvest(crop_name, area_mu):
        session = get_session()
        crop = session.query(CropCatalog).filter(CropCatalog.name == crop_name).first()
        session.close()
        if not crop:
            return 0.0
        base_yield = 400
        if crop.season == "春季":
            factor = 1.1
        elif crop.season == "夏季":
            factor = 0.9
        else:
            factor = 1.0
        return round(area_mu * base_yield * factor, 1)

    @staticmethod
    def delete_crop(crop_id):
        session = get_session()
        crop = session.query(CropCatalog).filter(CropCatalog.id == crop_id).first()
        if not crop:
            session.close()
            return False, "作物不存在"
        session.delete(crop)
        session.commit()
        session.close()
        return True, "删除成功"

    @staticmethod
    def update_crop(crop_id, **kwargs):
        session = get_session()
        crop = session.query(CropCatalog).filter(CropCatalog.id == crop_id).first()
        if not crop:
            session.close()
            return False, "作物不存在"
        for k, v in kwargs.items():
            if hasattr(crop, k):
                setattr(crop, k, v)
        session.commit()
        session.close()
        return True, "更新成功"