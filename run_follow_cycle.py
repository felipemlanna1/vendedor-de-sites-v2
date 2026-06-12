#!/usr/bin/env python3
"""
Runner SUPERVISIONADO de 1 ciclo de follow assistido (Veera).
Ver research/instagram-follow-strategy-veera.md.

NAO e um loop autonomo. Faz UM ciclo: colhe iscas -> preview -> sua confirmacao
-> segue lote pequeno (tetos de 2026) -> logout. Pra repetir, rode de novo (o
cooldown e respeitado). Pare a qualquer momento com Ctrl-C.

Credenciais por ENV (nunca em codigo/chat):
    export IG_USERNAME="conta_secundaria"
    export IG_PASSWORD="..."

Uso:
    ./.venv/bin/python run_follow_cycle.py                 # ciclo completo c/ confirmacao
    ./.venv/bin/python run_follow_cycle.py --harvest-only  # so colhe + preview (zero follow)
    ./.venv/bin/python run_follow_cycle.py --iscas voysaude,litisaude --limit 8
"""

import argparse
import json
import os
import sys

import instagram_lead_mcp as ig


def jprint(title, raw):
    print(f"\n=== {title} ===")
    try:
        print(json.dumps(json.loads(raw), ensure_ascii=False, indent=2))
    except (json.JSONDecodeError, TypeError):
        print(raw)


def default_iscas():
    # Mistura: alguns nacionais (volume) + algumas regionais (geo). Conservador:
    # ~3 calls por isca, teto de 30 calls/sessao -> no maximo ~8 iscas por ciclo.
    nac = ig.ISCA_SOURCES["nacionais"][:2]      # voysaude, litisaude
    reg = ig.ISCA_SOURCES["regionais"][:3]      # 3 clinicas regionais
    return nac + reg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iscas", default="", help="lista @ separada por virgula (default: amostra)")
    ap.add_argument("--limit", type=int, default=8, help="tamanho do lote de follow")
    ap.add_argument("--min-intent", type=int, default=1, help="score minimo de intencao (1=MORNO+)")
    ap.add_argument("--harvest-only", action="store_true", help="so colhe + preview, nao segue")
    ap.add_argument("--no-harvest", action="store_true", help="nao colhe; segue a fila ja existente")
    ap.add_argument("--yes", action="store_true", help="pula a confirmacao (ainda respeita os tetos)")
    args = ap.parse_args()

    user = os.environ.get("IG_USERNAME")
    pwd = os.environ.get("IG_PASSWORD")
    if not user or not pwd:
        print("ERRO: defina IG_USERNAME e IG_PASSWORD no ambiente (export ...). "
              "Use a conta SECUNDARIA, nunca a @veera.")
        sys.exit(2)

    iscas = [s.strip().lstrip("@") for s in args.iscas.split(",") if s.strip()] or default_iscas()

    # 1. Cooldown + login
    print(ig.instagram_check_cooldown())
    login_res = ig.instagram_login(user, pwd)
    print(login_res)
    if login_res.startswith("BLOQUEADO") or login_res.startswith("CHALLENGE") or login_res.startswith("Erro"):
        sys.exit(1)

    try:
        # 2. Colheita (Stage 0) — para sozinho se bater rate-limit
        if args.no_harvest:
            print("\n--no-harvest: pulando colheita, usando fila existente.")
        else:
            print(f"\nColhendo de {len(iscas)} iscas: {', '.join('@'+i for i in iscas)}")
            for handle in iscas:
                try:
                    jprint(f"harvest @{handle}", ig.instagram_harvest_isca(handle))
                except Exception as e:
                    print(f"[parou a colheita: {e}]")
                    break

        # 3. Estado da fila + preview (dry_run)
        jprint("fila", ig.instagram_queue_stats())
        preview = ig.instagram_follow_batch(limit=args.limit, min_intent=args.min_intent, dry_run=True)
        jprint("PREVIEW (quem seria seguido)", preview)

        if args.harvest_only:
            print("\n--harvest-only: nada seguido. Fila salva pra proximo ciclo.")
            return

        # 4. Confirmacao humana (mantem supervisionado)
        if not args.yes:
            try:
                resp = input(f"\nSeguir esses ate {args.limit}? [s/N] ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                resp = "n"
            if resp not in ("s", "sim", "y", "yes"):
                print("Cancelado. Nada seguido.")
                return

        # 5. Execucao do lote (tetos de sessao/dia + cooldown aplicados dentro)
        res = ig.instagram_follow_batch(limit=args.limit, min_intent=args.min_intent, dry_run=False)
        jprint("RESULTADO", res)

    finally:
        # 6. Logout sempre (salva cooldown)
        print("\n" + ig.instagram_logout())


if __name__ == "__main__":
    main()
