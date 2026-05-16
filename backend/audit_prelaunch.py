"""
audit_prelaunch.py
Checklist automático pre-launch — Capa 1 §8 + Módulo L.
Ejecutar con: python audit_prelaunch.py
"""
import os
import sys
import subprocess
from pathlib import Path

ROOT    = Path(__file__).parent
APP_DIR = ROOT / "app"

PASS = "✅"
FAIL = "❌"
WARN = "⚠️ "

results = []

def check(label: str, ok: bool, detail: str = "") -> None:
    icon = PASS if ok else FAIL
    results.append((ok, f"{icon} {label}" + (f" — {detail}" if detail else "")))

def grep(pattern: str, path: Path) -> list[str]:
    hits = []
    for f in path.rglob("*.py"):
        for i, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            if pattern.lower() in line.lower():
                hits.append(f"{f.relative_to(ROOT)}:{i}: {line.strip()}")
    return hits

print("\n" + "="*56)
print("  TRADING BOT — PRE-LAUNCH SECURITY AUDIT")
print("="*56 + "\n")

# 1. .env existe y no está en git
env_file = ROOT / ".env"
check("1. .env file exists",         env_file.exists(), ".env not found — copy from .env.example")
gitignore = (ROOT.parent / ".gitignore").read_text()
check("2. .env in .gitignore",       ".env" in gitignore)

# 2. No secrets hardcodeados
secret_patterns = ["sk-", "password=", "secret=", "apikey="]
hits = []
for p in secret_patterns:
    found = [h for h in grep(p, APP_DIR) if "settings." not in h and "your_" not in h and "#" not in h.split(":")[-1][:5]]
    hits.extend(found)
check("3. No hardcoded secrets",     len(hits) == 0, f"{len(hits)} potential secrets found" if hits else "")

# 3. No utcnow() deprecated
utcnow_hits = grep("utcnow()", APP_DIR)
check("4. No deprecated utcnow()",   len(utcnow_hits) == 0, f"{len(utcnow_hits)} hits" if utcnow_hits else "")

# 4. No python-jose
jose_hits = grep("from jose", APP_DIR)
check("5. Using PyJWT not python-jose", len(jose_hits) == 0)

# 5. No SQL f-strings
sql_hits = [h for h in grep('f"SELECT', APP_DIR) + grep("f'SELECT", APP_DIR)]
check("6. No SQL string concatenation", len(sql_hits) == 0, f"{len(sql_hits)} hits" if sql_hits else "")

# 6. Security headers en main.py
main_py = (APP_DIR / "main.py").read_text()
for header in ["X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy",
               "Permissions-Policy", "Content-Security-Policy"]:
    check(f"7. Header: {header}", header in main_py)

# 7. CORS no wildcard
cors_wildcard = '"*"' in main_py and "allow_origins" in main_py
check("8. CORS not wildcard",       not cors_wildcard or "ALLOWED_ORIGINS" in main_py)

# 8. Rate limiting presente
check("9. Rate limiting in main.py", "slowapi" in main_py or "Limiter" in main_py)

# 9. Whitelist de tickers
config_schema = (APP_DIR / "schemas" / "config.py").read_text()
check("10. Ticker whitelist enforced", "TICKER_WHITELIST" in config_schema)

# 10. Límite diario API (Módulo L)
analyzer = (APP_DIR / "services" / "ai" / "news_analyzer.py").read_text()
check("11. OpenAI daily call limit",  "OPENAI_DAILY_CALL_LIMIT" in analyzer or "daily_limit" in analyzer.lower())

# 11. System prompt separado (Módulo L)
check("12. System prompt separated",  "_SYSTEM_PROMPT" in analyzer)

# 12. No localStorage en frontend
frontend_src = ROOT.parent / "frontend" / "src"
if frontend_src.exists():
    ls_hits = []
    for f in frontend_src.rglob("*.tsx"):
        content = f.read_text()
        if "localStorage" in content and "//" not in content.split("localStorage")[0].split("\n")[-1]:
            ls_hits.append(str(f))
    check("13. No localStorage in React", len(ls_hits) == 0)
else:
    check("13. No localStorage in React", True, "frontend/src not found — skipped")

# 13. Health check
check("14. Health check endpoint",   "/health" in main_py)

# 14. Structured logging
logging_py = (APP_DIR / "core" / "logging.py").read_text()
check("15. Structured JSON logging", "JSONFormatter" in logging_py)

# --- Resultado ---
print("\n".join(r[1] for r in results))
total   = len(results)
passed  = sum(1 for r in results if r[0])
failed  = total - passed

print(f"\n{'='*56}")
print(f"  RESULT: {passed}/{total} checks passed")
if failed == 0:
    print("  🟢 ALL CHECKS PASSED — ready for launch")
else:
    print(f"  🔴 {failed} checks failed — fix before launch")
print("="*56 + "\n")

sys.exit(0 if failed == 0 else 1)
