"""Messages are written in Turkish; web/lang/<code>.json maps them to other languages."""
import contextvars
import json
import re
from pathlib import Path

DICTS = {f.stem: json.loads(f.read_text("utf-8")) for f in sorted((Path(__file__).parent / "web" / "lang").glob("*.json"))}
lang = contextvars.ContextVar("lang", default="tr")  # set per request, inherited by the tasks it starts


def tr(text, *args):
    words = DICTS.get(lang.get(), {})
    text = words.get(text, text)
    for i, a in enumerate(args):
        text = text.replace(f"{{{i}}}", str(a))
    if one := words.get("_singular"):  # "1 models" => "1 model"
        text = re.sub(rf"(?<![\d.,])1 ({one})s\b", r"1 \1", text)
    return text
