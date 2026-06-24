from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Enum, UniqueConstraint
from database import Base
import enum

class UserRole(enum.Enum):
    ADMIN = "管理员"
    OPERATOR = "操作员"
    VIEWER = "查看者"

class Identity(enum.Enum):
    INDIVIDUAL = "个体户"
    COMPANY_ADMIN = "公司管理员"
    COMPANY_STAFF = "公司员工"

class FieldStatus(enum.Enum):
    IDLE = "闲置"
    PLANTED = "已种植"
    IRRIGATING = "灌溉中"
    HARVESTING = "待收获"

class RecordStatus(enum.Enum):
    PENDING = "待审核"
    APPROVED = "已批准"
    COMPLETED = "已完成"
    REJECTED = "已驳回"

class AlertLevel(enum.Enum):
    INFO = "信息"
    WARNING = "警告"
    CRITICAL = "严重"

class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True)
    name = Column(String(80), nullable=False)
    invite_code = Column(String(20), unique=True, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(128), nullable=False)
    identity = Column(Enum(Identity), default=Identity.INDIVIDUAL)
    role = Column(Enum(UserRole), default=UserRole.VIEWER)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)

class Field(Base):
    __tablename__ = "fields"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    name = Column(String(80), nullable=False)
    area_mu = Column(Float, nullable=False)
    location = Column(String(200))
    soil_type = Column(String(50))
    status = Column(Enum(FieldStatus), default=FieldStatus.IDLE)
    current_crop = Column(String(80))
    plant_date = Column(Date)

class CropCatalog(Base):
    __tablename__ = "crop_catalog"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    name = Column(String(80), nullable=False)
    growth_days = Column(Integer, nullable=False)
    season = Column(String(20))
    min_temp = Column(Float)
    max_temp = Column(Float)
    __table_args__ = (UniqueConstraint('team_id', 'name', name='_team_crop_uc'),)

class FarmRecord(Base):
    __tablename__ = "farm_records"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    field_id = Column(Integer, ForeignKey("fields.id"))
    operation = Column(String(120))
    operator = Column(String(50))
    record_date = Column(Date)
    detail = Column(String(500))
    status = Column(Enum(RecordStatus), default=RecordStatus.PENDING)

class InventoryItem(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    item_name = Column(String(80), nullable=False)
    category = Column(String(40))
    quantity = Column(Float, default=0)
    unit = Column(String(10))
    safety_stock = Column(Float, default=0)

class SaleOrder(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    crop_name = Column(String(80))
    quantity_kg = Column(Float)
    unit_price = Column(Float)
    buyer = Column(String(100))
    sale_date = Column(Date)
    total_amount = Column(Float)

class PurchaseOrder(Base):
    __tablename__ = "purchases"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    item_name = Column(String(80))
    quantity = Column(Float)
    unit_price = Column(Float)
    supplier = Column(String(100))
    order_date = Column(Date)
    total_amount = Column(Float)

class AlertRule(Base):
    __tablename__ = "alert_rules"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    target_type = Column(String(40))
    target_id = Column(Integer)
    condition = Column(String(200))
    level = Column(Enum(AlertLevel), default=AlertLevel.WARNING)
    active = Column(Integer, default=1)

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    name = Column(String(80))
    eq_type = Column(String(40))
    status = Column(String(20), default="正常")
    last_maintain = Column(Date)

class IrrigationPlan(Base):
    __tablename__ = "irrigation"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    field_id = Column(Integer, ForeignKey("fields.id"))
    start_time = Column(DateTime)
    duration_hours = Column(Float)
    water_amount = Column(Float)
    executed = Column(Integer, default=0)

class HarvestRecord(Base):
    __tablename__ = "harvests"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    field_id = Column(Integer, ForeignKey("fields.id"))
    crop_name = Column(String(80))
    yield_kg = Column(Float)
    harvest_date = Column(Date)
    quality = Column(String(20))

class Personnel(Base):
    __tablename__ = "personnel"
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    name = Column(String(50))
    position = Column(String(50))
    phone = Column(String(20))
    hire_date = Column(Date)

all_models = [Team, User, Field, CropCatalog, FarmRecord, InventoryItem, SaleOrder, PurchaseOrder,
              AlertRule, Equipment, IrrigationPlan, HarvestRecord, Personnel]