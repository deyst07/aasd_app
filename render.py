import re
import unicodedata
from pathlib import Path

from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "templates"))


def format_number(value, digits=0):
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".replace(",", " ")


templates.env.filters["num"] = format_number


def normalize_app_name(value):
    if value is None:
        return "—"
    value = unicodedata.normalize("NFKC", str(value))
    value = "".join(
        char for char in value
        if unicodedata.category(char) not in {"So", "Cs"}
        and char not in {"\ufe0f", "\u200d"}
    )
    value = re.sub(r"\s+", " ", value).strip()
    quote_chars = "\"'`“”‘’«»‹›"
    previous = None
    while value and value != previous:
        previous = value
        value = value.strip().strip(quote_chars).strip()
    return value or "Без названия"


templates.env.filters["appname"] = normalize_app_name
