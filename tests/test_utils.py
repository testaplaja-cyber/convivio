from models.utils import calculate_recipe_nutrition, clamp, fmt_time


def test_clamp():
    assert clamp(5, 0, 10) == 5
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10


def test_fmt_time():
    assert fmt_time(0) == "00:00"
    assert fmt_time(65) == "01:05"
    assert fmt_time(24 * 60 + 75) == "01:15"


def test_calculate_recipe_nutrition_nonexistent():
    # Nonexistent recipe should return default nutrition (0.5)
    assert calculate_recipe_nutrition("__nonexistent__recipe__") == 0.5
