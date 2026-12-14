from datetime import date

# WMA (World Masters Athletics) Age-Grading Factors for 5000m / 5K Running
# Factors represent the ratio of world best time for a given age to the open world record.

WMA_FACTORS_MEN = {
    15: 0.990, 16: 0.985, 17: 0.982, 18: 0.988, 19: 0.995,
    20: 1.000, 25: 1.000, 30: 1.005, 35: 1.018, 40: 1.048,
    45: 1.088, 50: 1.138, 55: 1.198, 60: 1.268, 65: 1.348,
    70: 1.438, 75: 1.542, 80: 1.662, 85: 1.802, 90: 1.982
}

WMA_FACTORS_WOMEN = {
    15: 0.988, 16: 0.984, 17: 0.982, 18: 0.987, 19: 0.994,
    20: 1.000, 25: 1.000, 30: 1.006, 35: 1.020, 40: 1.052,
    45: 1.094, 50: 1.146, 55: 1.208, 60: 1.282, 65: 1.366,
    70: 1.462, 75: 1.574, 80: 1.702, 85: 1.852, 90: 2.042
}

OPEN_WORLD_RECORD_5K_SECONDS = {
    "M": 755.0,  # 12:35 (Joshua Cheptegei world record approx)
    "F": 846.0   # 14:06 (Letesenbet Gidey world record approx)
}

def get_wma_factor(age: int, gender: str = "M") -> float:
    table = WMA_FACTORS_WOMEN if gender.upper() == "F" else WMA_FACTORS_MEN
    if age in table:
        return table[age]
    # Find closest lower and upper age keys for interpolation
    ages = sorted(table.keys())
    if age <= ages[0]:
        return table[ages[0]]
    if age >= ages[-1]:
        return table[ages[-1]]

    lower_age = max([a for a in ages if a <= age])
    upper_age = min([a for a in ages if a >= age])
    if lower_age == upper_age:
        return table[lower_age]

    f_lower = table[lower_age]
    f_upper = table[upper_age]

    # Linear interpolation
    return f_lower + (f_upper - f_lower) * (age - lower_age) / (upper_age - lower_age)

def calculate_age(birth_date: date) -> int:
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def evaluate_wma_performance(actual_5k_seconds: float, birth_date: date, gender: str = "M") -> dict:
    age = calculate_age(birth_date)
    factor = get_wma_factor(age, gender)

    # Age-graded equivalent time (what an open runner runs for same physiological effort)
    equivalent_open_seconds = actual_5k_seconds / factor

    wr_seconds = OPEN_WORLD_RECORD_5K_SECONDS.get(gender.upper(), 755.0)

    # Age-Graded Percentage (AGP) = (WR / Equivalent_Open_Time) * 100
    agp = (wr_seconds / equivalent_open_seconds) * 100.0 if equivalent_open_seconds > 0 else 0.0
    agp = round(agp, 1)

    # Classification category
    if agp >= 90.0:
        category = "Clase Mundial (World Class)"
    elif agp >= 80.0:
        category = "Clase Nacional (National Class)"
    elif agp >= 70.0:
        category = "Clase Regional (Regional Class)"
    elif agp >= 60.0:
        category = "Avanzado / Local (Advanced)"
    elif agp >= 50.0:
        category = "Intermedio (Intermediate)"
    else:
        category = "Fitness / Principiante (Novice)"

    eq_mins = int(equivalent_open_seconds // 60)
    eq_secs = int(equivalent_open_seconds % 60)
    equivalent_time_str = f"{eq_mins}:{eq_secs:02d} min"

    return {
        "age": age,
        "gender": gender.upper(),
        "wma_factor": round(factor, 3),
        "age_graded_percentage": agp,
        "equivalent_open_time": equivalent_time_str,
        "category": category
    }
