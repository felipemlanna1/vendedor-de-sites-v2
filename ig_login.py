#!/usr/bin/env python3
"""
ig_login.py — login ÚNICO com 2FA. Rode VOCÊ mesmo (você digita seu código).
Salva a sessão em ig_session.json; depois o follow_loop.py reusa sem 2FA.

Uso:
    ./.venv/bin/python ig_login.py
"""
import os

from instagrapi import Client
from instagrapi.exceptions import TwoFactorRequired

BASE = os.path.dirname(os.path.abspath(__file__))
SESSION_FILE = os.path.join(BASE, "ig_session.json")


def load_env(path):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


load_env(os.path.join(BASE, ".env"))
USER = os.environ.get("IG_USERNAME", "").strip()
PWD = os.environ.get("IG_PASSWORD", "").strip()

if not USER or not PWD:
    raise SystemExit("Preencha IG_USERNAME e IG_PASSWORD no .env.")

cl = Client()
cl.delay_range = [8, 14]

try:
    cl.login(USER, PWD)
    print("Login OK (sem 2FA).")
except TwoFactorRequired:
    code = input("Código 2FA (6 dígitos do WhatsApp/SMS/app): ").strip()
    cl.login(USER, PWD, verification_code=code)
    print("Login OK com 2FA.")

# SALVA IMEDIATAMENTE — antes de qualquer chamada frágil que possa travar.
cl.dump_settings(SESSION_FILE)
print(f"✅ Sessão SALVA em {SESSION_FILE}.")

# Validação best-effort (se travar/falhar, não importa: a sessão já está salva).
try:
    cl.get_timeline_feed()
    print("✅ Sessão validada. Pode rodar o follow_loop.")
except Exception as e:
    print(f"(aviso: validação do feed falhou: {e} — mas a sessão já está salva, segue)")
