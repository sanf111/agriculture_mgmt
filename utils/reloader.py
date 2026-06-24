import importlib
import sys

_MODULES = [
    "services.auth_service",
    "services.field_service",
    "services.crop_service",
    "services.farm_record_service",
    "services.inventory_service",
    "services.sales_service",
    "services.purchase_service",
    "services.report_service",
    "services.alert_service",
    "services.equipment_service",
    "services.irrigation_service",
    "services.harvest_service",
    "services.personnel_service",
    "views.field_view",
    "views.crop_view",
    "views.farm_record_view",
    "views.inventory_view",
    "views.sales_view",
    "views.purchase_view",
    "views.report_view",
    "views.alert_view",
    "views.equipment_view",
    "views.irrigation_view",
    "views.harvest_view",
    "views.personnel_view",
]

def reload_all():
    for mod_name in _MODULES:
        if mod_name in sys.modules:
            try:
                importlib.reload(sys.modules[mod_name])
            except Exception as e:
                print(f"重载 {mod_name} 失败: {e}")
    return True