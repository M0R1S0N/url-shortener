import string
import random
from typing import Optional

def generate_short_code(length: int = 6) -> str:
    """Генерирует случайный короткий код"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def is_valid_url(url: str) -> bool:
    """Проверяет валидность URL"""
    return url.startswith(('http://', 'https://'))