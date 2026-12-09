"""Форматирование времени приготовления рецепта на русском языке."""


def _pluralize_ru(value: int, forms: tuple[str, str, str]) -> str:
    """Выбирает правильное склонение слова для целого числа."""
    mod100 = value % 100
    mod10 = value % 10
    if 11 <= mod100 <= 14:
        return forms[2]
    if mod10 == 1:
        return forms[0]
    if 2 <= mod10 <= 4:
        return forms[1]
    return forms[2]


def format_cooking_time(total_minutes: int) -> str:
    """Преобразует минуты в строку вида '2 часа', '1 час 20 минут', '25 минут'."""
    minutes = max(0, int(total_minutes))
    hours = minutes // 60
    rem_minutes = minutes % 60
    parts: list[str] = []
    if hours > 0:
        hour_word = _pluralize_ru(hours, ("час", "часа", "часов"))
        parts.append(f"{hours} {hour_word}")
    if rem_minutes > 0 or hours == 0:
        min_word = _pluralize_ru(rem_minutes, ("минута", "минуты", "минут"))
        parts.append(f"{rem_minutes} {min_word}")
    return " ".join(parts)
