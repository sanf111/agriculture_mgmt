def validate_positive_number(value, name="数值"):
    try:
        v = float(value)
        if v <= 0:
            return False, f"{name}必须大于0"
        return True, ""
    except:
        return False, f"{name}格式错误"