"""Tokenizer comparison with the real tokenizer files from Hugging Face."""
import asyncio
import re

import httpx
from tokenizers import Tokenizer

from . import providers, store
from .colab import REPO
from .i18n import tr

DIR = store.HOME / "tokenizers"
_cache = {}


class TokenError(Exception):
    pass


async def load(repo):
    if not REPO.fullmatch(repo):
        raise TokenError(tr("Model adı kullanıcı/model biçiminde olmalı."))
    if repo in _cache:
        return _cache[repo]
    DIR.mkdir(exist_ok=True)
    f = DIR / (re.sub(r"[^\w.-]", "__", repo) + ".json")
    if not f.exists():
        key = store.get_key("huggingface")
        auth = {"Authorization": f"Bearer {key}"} if key else {}
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=60) as c:
                r = await c.get(f"https://huggingface.co/{repo}/resolve/main/tokenizer.json", headers=auth)
        except httpx.HTTPError:
            raise TokenError(tr("Hugging Face'e ulaşılamadı."))
        if r.status_code in (401, 403):
            raise TokenError(tr("Bu model izin istiyor. Model sayfasında koşulları kabul et ve tekrar dene.") if key else
                             tr("Bu model izin istiyor. Hugging Face'teki sayfasında koşulları kabul et ve Modeller sayfasından Hugging Face'i bağla."))
        if r.status_code != 200:
            raise TokenError(tr("Bu modelde tokenizer.json dosyası yok."))
        f.write_bytes(r.content)
    try:
        _cache[repo] = await asyncio.to_thread(Tokenizer.from_file, str(f))
    except Exception:
        f.unlink(missing_ok=True)
        raise TokenError(tr("Tokenizer dosyası okunamadı."))
    return _cache[repo]


async def split(repo, text):
    t = await load(repo)
    enc = t.encode(text, add_special_tokens=False)
    pieces, end = [], 0
    for a, b in enc.offsets:
        # bytes of one character can be split over several tokens
        pieces.append(text[max(a, end):b] if b > end else "")
        end = max(end, b)
    return {"count": len(enc.ids), "pieces": pieces, "vocab": t.get_vocab_size()}


async def count_api(pid, model, text):
    """API models hide their tokenizer, so measure it: usage with the text minus usage without."""
    async def used(s):
        _, st = await providers.ask(pid, model, [{"role": "user", "content": s}], max_tokens=16)
        if not st.get("exact"):
            raise TokenError(tr("Bu provider token sayısını bildirmiyor."))
        return st["usage"]["in"]
    a, b = await asyncio.gather(used("." + text), used("."))
    return {"count": a - b, "pieces": None, "vocab": None}
