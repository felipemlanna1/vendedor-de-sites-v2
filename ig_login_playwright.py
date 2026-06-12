#!/usr/bin/env python3
"""
ig_login_playwright.py — login pelo NAVEGADOR (visível). Você digita usuário,
senha e 2FA na própria tela da Instagram. O script detecta o login e captura o
cookie `sessionid`, salvando em .env (IG_SESSIONID). Depois o follow_loop usa.

Roda: ./.venv/bin/python ig_login_playwright.py   (abre janela do Chromium)
"""
import os
import time

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(BASE, ".env")
PROFILE = os.path.join(BASE, ".pw_profile")


def set_env_var(key, value):
    """Adiciona/atualiza KEY=value no .env (mantém o resto)."""
    lines = []
    if os.path.exists(ENV):
        with open(ENV, encoding="utf-8") as f:
            lines = f.read().splitlines()
    out, found = [], False
    for ln in lines:
        if ln.strip().startswith(key + "="):
            out.append(f"{key}={value}")
            found = True
        else:
            out.append(ln)
    if not found:
        out.append(f"{key}={value}")
    with open(ENV, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def main():
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE,
            headless=False,
            viewport={"width": 1280, "height": 820},
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(
            "https://www.instagram.com/accounts/login/",
            wait_until="domcontentloaded",
        )
        print(">>> Faça login NA JANELA do navegador (usuário, senha e o 2FA do WhatsApp).")
        print(">>> Aguardando o login (até 5 min)...", flush=True)

        sid = None
        for _ in range(150):  # 150 x 2s = 5 min
            try:
                cookies = ctx.cookies("https://www.instagram.com")
                sid = next(
                    (c["value"] for c in cookies
                     if c["name"] == "sessionid" and c.get("value")),
                    None,
                )
            except Exception:
                sid = None
            if sid:
                break
            time.sleep(2)

        if sid:
            set_env_var("IG_SESSIONID", sid)
            print("✅ LOGIN DETECTADO! sessionid salvo no .env. Pode fechar a janela.", flush=True)
        else:
            print("✗ Não detectei login em 5 min. Rode de novo e faça o login na janela.", flush=True)

        time.sleep(2)
        ctx.close()


if __name__ == "__main__":
    main()
