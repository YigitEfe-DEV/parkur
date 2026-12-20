"""Run Hugging Face models on a Colab GPU through Google's official `colab` CLI."""
import asyncio
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from . import store
from .i18n import tr

SESSION = "parkur"
MARK = "@@PARKUR@@"
REPO = re.compile(r"[A-Za-z0-9][\w.-]{0,95}/[A-Za-z0-9][\w.-]{0,95}")
_lock = asyncio.Lock()       # one GPU, one job at a time
_FLAG = store.HOME / "colab-gpu"   # remembers a GPU that outlives an app restart, so it is not left running unseen
state = {"gpu": _FLAG.read_text() if _FLAG.exists() else None, "loaded": None, "busy": "", "log": []}


def _gpu(name):
    state.update(gpu=name, loaded=None)
    _FLAG.write_text(name) if name else _FLAG.unlink(missing_ok=True)

# Sent once per runtime. Everything the app passes in later is a JSON literal.
KERNEL = r'''
import gc, json, math, os, subprocess, sys, time
try:
    with open("/content/parkur-hf") as f: os.environ["HF_TOKEN"] = f.read().strip()
    os.remove("/content/parkur-hf")
except OSError: pass
M = "@@PARKUR@@"
def _emit(**k): print(M + json.dumps(k, ensure_ascii=False), flush=True)
def pk_load(repo, quant):
    global model, tok
    import importlib.util, torch
    if quant == "4bit" and importlib.util.find_spec("bitsandbytes") is None:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bitsandbytes", "accelerate"], check=True)
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    model = tok = None; gc.collect(); torch.cuda.empty_cache()
    bf16 = torch.cuda.is_bf16_supported(including_emulation=False); dt = torch.bfloat16 if bf16 else torch.float16
    kw = {"device_map": "auto", "dtype": dt}
    if quant == "4bit":
        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dt)
    t = time.time(); tok = AutoTokenizer.from_pretrained(repo); model = AutoModelForCausalLM.from_pretrained(repo, **kw).eval()
    _emit(ok=True, seconds=round(time.time()-t), vram=round(torch.cuda.max_memory_allocated()/1e9, 2), chat=bool(tok.chat_template), gpu=torch.cuda.get_device_name(0), dtype=str(dt))
def pk_generate(items, rep):
    import torch
    for it in items:
        try:
            if it.get("messages") and tok.chat_template:
                try: text = tok.apply_chat_template(it["messages"], tokenize=False, add_generation_prompt=True, enable_thinking=False)
                except Exception: text = tok.apply_chat_template([{"role": "user", "content": "\n\n".join(m["content"] for m in it["messages"])}], tokenize=False, add_generation_prompt=True)
                enc = tok(text, return_tensors="pt", add_special_tokens=False)
            else: enc = tok(it["prompt"], return_tensors="pt")
            enc = {k: v.to(model.device) for k, v in enc.items() if k in ("input_ids", "attention_mask")}; n = enc["input_ids"].shape[1]
            kw = dict(max_new_tokens=it["max_tokens"], do_sample=False, repetition_penalty=rep, pad_token_id=tok.pad_token_id or tok.eos_token_id)
            if it.get("stop"): kw |= dict(stop_strings=it["stop"], tokenizer=tok)
            t = time.time()
            with torch.no_grad(): out = model.generate(**enc, **kw)
            dt = time.time()-t; new = out[0][n:]; s = tok.decode(new, skip_special_tokens=True)
            for x in it.get("stop") or []: s = s.split(x)[0]
            _emit(id=it["id"], text=s, tin=int(n), tout=int(len(new)), seconds=round(dt, 2))
        except Exception as e: _emit(id=it["id"], error=f"{type(e).__name__}: {e}"[:300])
def pk_bpb(items):
    import torch
    for it in items:
        try:
            ids = tok(it["text"], return_tensors="pt")["input_ids"].to(model.device)
            bos = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
            if ids[0, 0].item() != bos: ids = torch.cat([torch.tensor([[bos]], device=ids.device), ids], 1)
            with torch.no_grad(): loss = model(ids, labels=ids).loss.item()
            n = ids.shape[1]-1; _emit(id=it["id"], bpb=loss*n/math.log(2)/len(it["text"].encode()), tokens=n)
        except Exception as e: _emit(id=it["id"], error=f"{type(e).__name__}: {e}"[:300])
_emit(ok=True)
'''


class ColabError(Exception):
    pass


def cli():
    for c in (os.getenv("PARKUR_COLAB"), shutil.which("colab"), str(Path.home() / ".local/bin/colab")):
        if c and Path(c).exists():
            return c
    return None


def _log(line):
    line = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", line).strip()
    if line:
        state["log"] = [*state["log"][-30:], line[:240]]


def _env():
    """A packaged Linux app changes the library path; other programs must not inherit that."""
    e = dict(os.environ)
    old = e.pop("LD_LIBRARY_PATH_ORIG", None)
    if old is not None:
        e["LD_LIBRARY_PATH"] = old
    return e


async def _call(*args, stdin=None, on_mark=None, timeout=None):
    exe = cli()
    if not exe:
        raise ColabError(tr("Colab aracı kurulu değil."))
    p = await asyncio.create_subprocess_exec(exe, *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                                             stderr=asyncio.subprocess.STDOUT, limit=16 * 1024 * 1024, env=_env())
    tail = []

    async def pump():
        if stdin is not None:
            p.stdin.write(stdin.encode())
            await p.stdin.drain()
        p.stdin.close()
        async for raw in p.stdout:
            line = raw.decode("utf-8", "replace").rstrip("\n").split("\r")[-1]
            if MARK in line:
                if on_mark:
                    on_mark(json.loads(line.split(MARK, 1)[1]))
            else:
                _log(line)
                tail.append(line)
                del tail[:-25]
        return await p.wait()
    try:
        code = await asyncio.wait_for(pump(), timeout)
    except TimeoutError:
        raise ColabError(tr("Colab zamanında cevap vermedi. Giriş yapman gerekiyor olabilir."))
    finally:
        if p.returncode is None:
            p.kill()
            await p.wait()
    return code, "\n".join(tail)


async def _exec(code, on_mark):
    rc, tail = await _call("exec", "-s", SESSION, "--timeout", "0", stdin=code, on_mark=on_mark)
    if rc:
        last = next((ln for ln in reversed(tail.splitlines()) if ln.strip()), "?")
        if f"session '{SESSION}' not found" in tail.lower():
            _gpu(None)
        if "gated" in tail.lower() or "401 client" in tail.lower() or "403 client" in tail.lower():
            raise ColabError(tr("Bu model izin istiyor. Hugging Face'teki sayfasında koşulları kabul et ve Modeller sayfasından Hugging Face'i bağla."))
        raise ColabError(f"Colab: {last.strip()[:300]}")


def _lit(v):
    return f"json.loads({json.dumps(json.dumps(v, ensure_ascii=True))})"


async def _send_hf_token():
    """Gated models need it. Sent as a file, because the CLI keeps a history of executed code."""
    key = store.get_key("huggingface")
    if not key:
        return
    fd, tmp = tempfile.mkstemp()
    try:
        with os.fdopen(fd, "w") as f:
            f.write(key)
        rc, _ = await _call("upload", "-s", SESSION, tmp, "/content/parkur-hf", timeout=60)
        if rc:
            _log(tr("Hugging Face anahtarı Colab'a gönderilemedi, izin isteyen modeller açılmayabilir."))
    finally:
        os.unlink(tmp)


async def start(gpu="T4"):
    if gpu not in ("T4", "L4", "A100", "H100"):
        raise ColabError(tr("Bilinmeyen GPU."))
    async with _lock:
        if state["gpu"]:
            return  # `colab new` with a used name opens a second GPU and orphans the first
        state["busy"] = tr("{0} açılıyor", gpu)
        try:
            rc, tail = await _call("new", "-s", SESSION, "--gpu", gpu, timeout=240)
            if rc:
                raise ColabError(tr("Colab GPU vermedi: {0}", (tail.strip().splitlines() or ["?"])[-1][:240]))
            _gpu(gpu)  # from here on it costs quota, so remember it even if the next step fails
            got = []
            await _exec(KERNEL, got.append)
            if not got:
                raise ColabError(tr("Colab başladı ama cevap vermedi. GPU açık, kapatıp yeniden dene."))
        finally:
            state["busy"] = ""


async def stop():
    async with _lock:
        state["busy"] = tr("kapatılıyor")
        try:
            rc, tail = await _call("stop", "-s", SESSION, timeout=90)
            if rc and f"session '{SESSION}' not found" not in tail.lower():
                raise ColabError(tr("GPU kapatılamadı, hala açık olabilir. colab.research.google.com adresinden kontrol et."))
            _gpu(None)
        finally:
            state["busy"] = ""


async def _ensure(repo, quant):
    if not REPO.fullmatch(repo) or quant not in ("4bit", "none"):
        raise ColabError(tr("Model adı kullanıcı/model biçiminde olmalı."))
    if not state["gpu"] and _FLAG.exists():  # started by the app while we are the MCP server, or the other way round
        state["gpu"] = _FLAG.read_text()
    if not state["gpu"]:
        raise ColabError(tr("Önce Modeller sayfasından Colab GPU'yu başlat."))
    want = {"repo": repo, "quant": quant}
    if state["loaded"] and all(state["loaded"][k] == v for k, v in want.items()):
        return
    state.update(busy=tr("{0} yükleniyor", repo), loaded=None)
    got = []
    await _send_hf_token()
    await _exec(KERNEL, lambda _: None)  # cheap, and needed again after a kernel restart
    await _exec(f"pk_load({_lit(repo)}, {_lit(quant)})", got.append)
    if not got:
        raise ColabError(tr("Model yüklenemedi."))
    state["loaded"] = {**want, **got[-1]}


async def job(opts, items, on_item, kind="generate"):
    """Load the model if needed, then run the items; on_item gets each result as it arrives."""
    async with _lock:
        try:
            await _ensure(opts["repo"], opts.get("quant", "4bit"))
            state["busy"] = tr("{0} çalışıyor", opts["repo"])
            rep = float(opts.get("rep", 1.0))
            call = f"pk_bpb({_lit(items)})" if kind == "bpb" else f"pk_generate({_lit(items)}, {rep!r})"
            await _exec(call, on_item)
        finally:
            state["busy"] = ""
