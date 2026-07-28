from pathlib import Path
import re

raw = Path(".env").read_bytes()
text = None
for enc in ("utf-8", "utf-16", "utf-16-le", "gbk", "latin-1"):
    try:
        candidate = raw.decode(enc)
    except UnicodeDecodeError:
        continue
    if "DEEPSEEK_API_KEY" in candidate or "LLM_MODEL" in candidate:
        text = candidate
        break
if text is None:
    text = raw.decode("latin-1", errors="ignore")

clean: list[str] = []
for line in text.splitlines():
    line = line.strip().lstrip("\ufeff")
    line = re.sub(r"^[^A-Za-z0-9_#]+", "", line)
    if not line or line.startswith("#") or "=" not in line:
        continue
    key, value = line.split("=", 1)
    key = key.strip()
    value = value.strip().strip("\"'")
    if not re.fullmatch(r"[A-Z0-9_]+", key):
        continue
    if key == "LLM_MODEL":
        value = "deepseek-v4-flash"
    clean.append(f"{key}={value}")

keys = {item.split("=", 1)[0] for item in clean}
if "LLM_MODEL" not in keys:
    clean.append("LLM_MODEL=deepseek-v4-flash")
if "LLM_BASE_URL" not in keys:
    clean.append("LLM_BASE_URL=https://api.deepseek.com")

Path(".env").write_text("\n".join(clean) + "\n", encoding="utf-8")

for item in clean:
    key, value = item.split("=", 1)
    if "KEY" in key:
        print(f"{key}={'***SET***' if value else 'MISSING'}")
    else:
        print(item)
