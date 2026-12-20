"""Tests never touch your real data, keychain, providers or Colab."""
import os
import sys
import tempfile
from pathlib import Path

os.environ["PARKUR_HOME"] = tempfile.mkdtemp()
os.environ["PARKUR_KEYS"] = "file"
fake = Path(tempfile.mkdtemp()) / "colab"
fake.write_text(f"#!{sys.executable}\n" + (Path(__file__).parent / "fake_colab.py").read_text("utf-8"), "utf-8")
fake.chmod(0o755)
os.environ["PARKUR_COLAB"] = str(fake)
