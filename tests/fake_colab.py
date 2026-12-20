"""Stands in for the `colab` command: same protocol, no GPU."""
import json
import os
import re
import sys
from pathlib import Path

a = sys.argv[1:]
with open(Path(os.environ["PARKUR_HOME"]) / "colab-calls", "a", encoding="utf-8") as f:
    f.write(a[0] + "\n")
if a[0] == "exec":
    code = sys.stdin.read()
    compile(code, "kernel", "exec")
    out = lambda **k: print("@@PARKUR@@" + json.dumps(k), flush=True)
    args = [json.loads(json.loads(x)) for x in re.findall(r'json\.loads\(("(?:[^"\\]|\\.)*")\)', code)]
    print("gürültü")
    if code.startswith("pk_bpb"):
        for i in args[0]:
            out(id=i["id"], bpb=0.61, tokens=20)
    elif code.startswith("pk_generate"):
        with open(Path(os.environ["PARKUR_HOME"]) / "colab-prompts", "a", encoding="utf-8") as f:
            f.writelines("chat\n" if i["messages"] else "plain\n" for i in args[0])
        for i in args[0]:
            assert i["prompt"].endswith(("Yanıt:", "Answer:"))
            out(id=i["id"], text=" Cevap: 35", tin=50, tout=9, seconds=1.1)
    else:
        out(ok=True, vram=6.1)
