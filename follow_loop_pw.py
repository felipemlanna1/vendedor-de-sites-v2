#!/usr/bin/env python3
"""
follow_loop_pw.py — esteira de follow 100% no NAVEGADOR VISÍVEL (Playwright).
Você VÊ tudo acontecendo: abre posts de concorrentes, lê comentaristas, abre
perfis e clica em Seguir. Roda contínuo (paced + capped) até você fechar.

Reusa o login do perfil .pw_profile (faça login uma vez via ig_login_playwright.py
ou na primeira vez que este abrir). NÃO usa instagrapi (sem o login frágil de 2026).

Config no .env: IG_MAX_FOLLOWS_PER_DAY, _PER_HOUR, _DELAY_MIN/MAX, QUIET_START/END.
"""
import csv
import json
import os
import random
import re
import time
import unicodedata
from datetime import datetime


def _noacc(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "")
                   if unicodedata.category(c) != "Mn").lower()

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

import instagram_lead_mcp as eng  # score_intent, ISCA_SOURCES

BASE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(BASE, ".pw_profile")
STATE_FILE = os.path.join(BASE, "leads", "_cache", "follow_loop_state.json")
LEADS_CSV = os.path.join(BASE, "leads", "social_leads_pw.csv")

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+?55\s?)?(?:\(?\d{2}\)?[\s.-]?)?9?\d{4}[\s.-]?\d{4}")
# linhas de metadado do comentário (não são texto de comentário)
META_RE = re.compile(
    r"^\d+\s*(sem|semanas?|dias?|d|h|min|s|seg)\b|Responder|Ver respostas|"
    r"curtida|Editado|Curtido por|Original|Postar",
    re.IGNORECASE,
)
# NOTA: TARGET_QUEUE é definido após load_env() (lá embaixo), senão o .env não pega.


def append_lead(row):
    """Salva TODO perfil processado (seguido ou não) + email/contato se houver."""
    os.makedirs(os.path.dirname(LEADS_CSV), exist_ok=True)
    exists = os.path.exists(LEADS_CSV)
    with open(LEADS_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "handle", "full_name", "source_isca", "status",
            "email", "phone", "followers", "comment", "intent_tier", "at",
        ])
        if not exists:
            w.writeheader()
        w.writerow(row)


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
MAX_DAY = int(os.environ.get("IG_MAX_FOLLOWS_PER_DAY", "60"))
MAX_HOUR = int(os.environ.get("IG_MAX_FOLLOWS_PER_HOUR", "10"))
DELAY_MIN = int(os.environ.get("IG_FOLLOW_DELAY_MIN", "8"))
DELAY_MAX = int(os.environ.get("IG_FOLLOW_DELAY_MAX", "14"))
QUIET_START = int(os.environ.get("IG_QUIET_START", "23"))
QUIET_END = int(os.environ.get("IG_QUIET_END", "8"))
TARGET_QUEUE = int(os.environ.get("IG_TARGET_QUEUE", "1000"))
BATCH = int(os.environ.get("IG_BATCH", "3"))

# 🚨 Sinais de alerta/bloqueio do Instagram (aparecem ANTES do ban).
# Se detectados, a esteira para sozinha e cria a flag pra avisar o monitor.
BLOCK_FLAG = os.path.join(BASE, "leads", "_cache", "BLOCKED.flag")
BLOCK_RE = re.compile(
    r"a[çc][ãa]o bloqueada|tente novamente mais tarde|try again later|"
    r"we restrict certain activity|n[óo]s restringimos|restringimos certas|"
    r"temporariamente bloquead|temporarily blocked|limite de a[çc][õo]es|"
    r"we limit how often|por que voc[êe] est[áa] vendo isso|"
    r"voc[êe] n[ãa]o pode usar esse recurso",
    re.IGNORECASE,
)

PRO_RE = re.compile(
    r"m[ée]dic|\bdr[a]?\.|nutri|nutrolog|endocrin|clínic|clinic|\bcrm\b|\bcrn\b|"
    r"\bcref\b|\bcfm\b|jornalis|journalist|rep[óo]rter|assessoria|\bpress\b",
    re.IGNORECASE,
)
# profissional disfarçado no @ (ex: gabrielapaiva.med, dra_fulana, nutri_x)
HANDLE_PRO_RE = re.compile(
    r"^dra?[._]|[._]dra?$|\.med$|[._]med$|^med[._]|nutri|nutrolog|endocrin|"
    r"clinic|cl[ií]nica|consultorio|dermato|biomedic|esthetic|estetica",
    re.IGNORECASE,
)

# Gênero pelo NOME público (heurística PT-BR, sem biometria). Persona = mulher.
MALE_NAMES = {
    "joao", "jose", "pedro", "paulo", "carlos", "lucas", "gabriel", "rafael",
    "felipe", "bruno", "tiago", "thiago", "marcos", "andre", "luiz", "luis",
    "fabio", "rodrigo", "diego", "anderson", "wesley", "wellington", "matheus",
    "mateus", "gustavo", "leonardo", "ricardo", "eduardo", "daniel", "douglas",
    "vinicius", "caio", "igor", "alex", "alan", "junior", "claudio", "sergio",
    "roberto", "fernando", "marcelo", "cesar", "cleber", "antonio", "francisco",
    "manoel", "raimundo", "sebastiao", "geraldo", "jorge", "renato", "robson",
    "everton", "emerson", "leandro", "fabricio", "guilherme", "henrique",
    "victor", "vitor", "samuel", "davi", "david", "enzo", "arthur", "bernardo",
    "nicolas", "miguel", "heitor", "ramon", "jonas", "elias", "moises", "otavio",
}
FEMALE_NAMES = {
    "maria", "ana", "mariana", "juliana", "fernanda", "patricia", "sandra",
    "luana", "camila", "carla", "aline", "vanessa", "amanda", "leticia",
    "beatriz", "bruna", "larissa", "gabriela", "rafaela", "isabela", "jessica",
    "tatiane", "tatiana", "priscila", "simone", "rosangela", "rosilda",
    "elaine", "michele", "michelle", "andrea", "adriana", "cristiane", "denise",
    "monica", "veronica", "luciana", "viviane", "vivian", "renata", "claudia",
    "sonia", "sueli", "ines", "elis", "alice", "agatha", "helena", "valentina",
}


def likely_female(full_name):
    """True=feminino, False=masculino, None=incerto. Pelo 1º nome público."""
    if not full_name:
        return None
    fn = re.sub(r"[^a-z]", "", _noacc(full_name.strip().split()[0]))
    if not fn:
        return None
    if fn in MALE_NAMES:
        return False
    if fn in FEMALE_NAMES:
        return True
    if fn.endswith(("a", "ia", "ne", "ce", "ce", "lly", "ly")):
        return True
    if fn.endswith(("o", "os", "or", "el", "il", "son", "ton", "lho")):
        return False
    return None


def gender_from_handle(username):
    """Reforço: gênero pelo prefixo do @ (ex: fabiosoares→fabio=homem)."""
    h = re.sub(r"[^a-z]", "", _noacc(username))
    for nm in sorted(FEMALE_NAMES, key=len, reverse=True):
        if h.startswith(nm):
            return True
    for nm in sorted(MALE_NAMES, key=len, reverse=True):
        if h.startswith(nm):
            return False
    return None
# paths que NÃO são perfis de pessoa (+ a própria conta operadora)
NON_USER = {"explore", "reels", "reel", "p", "direct", "stories", "accounts",
            "about", "legal", "privacy", "developer", "directory", "web",
            "ads", "igtv", "tv", "challenge", "session", "emails", "popular",
            "veerasaude", ""}


def _today():
    return datetime.now().strftime("%Y-%m-%d")


def log(m):
    print(f"[{datetime.now():%H:%M:%S}] {m}", flush=True)


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            st = json.load(f)
        # vira o dia no startup: zera SÓ os contadores diários, PRESERVA a memória
        # (followed/seen_posts/queue/isca) — senão um relançamento no dia seguinte
        # apagava quem já seguimos e re-seguia tudo.
        if st.get("date") != _today():
            st["date"] = _today()
            st["day_count"] = 0
            st["hour_count"] = 0
        st.setdefault("hour", datetime.now().strftime("%Y-%m-%d %H"))
        st.setdefault("hour_count", 0)
        st.setdefault("queue", [])
        st.setdefault("followed", [])
        st.setdefault("seen_posts", [])
        st.setdefault("isca_index", 0)
        st.setdefault("isca_dry", 0)
        return st
    return {"date": _today(), "day_count": 0,
            "hour": datetime.now().strftime("%Y-%m-%d %H"), "hour_count": 0,
            "followed": [], "isca_index": 0, "seen_posts": [], "queue": [], "isca_dry": 0}


def save_state(st):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=2)


def in_quiet():
    h = datetime.now().hour
    return (QUIET_START <= h < QUIET_END) if QUIET_START <= QUIET_END \
        else (h >= QUIET_START or h < QUIET_END)


def is_logged_in(ctx):
    try:
        return any(c["name"] == "sessionid" and c.get("value")
                   for c in ctx.cookies("https://www.instagram.com"))
    except Exception:
        return False


def goto(page, url):
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(random.randint(1500, 2800))
        return True
    except PWTimeout:
        return False
    except Exception as e:
        log(f"  goto erro: {e}")
        return False


# Foco #1: Queima Diária (mulheres já em busca de emagrecimento/fitness),
# depois GLP-1 nacionais (Liti e VOY), esgotar antes das demais
PRIORITY_ISCAS = [
                  # HASHTAGS primeiro (grid enorme de posts recentes de muita gente
                  # postando sobre emagrecer) — fonte muito mais ampla que contas fixas.
                  "#emagrecer", "#emagrecimento", "#emagrecersaudavel", "#perderpeso",
                  "#lowcarb", "#dietalowcarb", "#reeducacaoalimentar", "#dieta",
                  "#projetoverao", "#foconadieta", "#vouemagrecer", "#emagrecimentofeminino",
                  "#vidasaudavel", "#emagrecercomsaude",
                  # depois as contas-fonte:
                  "queimadiaria",
                  # fontes grandes de emagrecimento/dieta/desafio (público feminino 35-55),
                  # validadas existirem (2026-06-10). Comentários cheios de "vou começar/quero emagrecer".
                  "karinapeloi", "emagrecer.com.receitas", "isabellalacerda_nutri",
                  "exercicioemcasa", "dieta_e_receitas_emagrecer", "receitasfitelowcarb",
                  "desafiofitness", "desafio21dias", "receitasfitness", "emagrecerdevez",
                  "julianeerezende", "fernandascheernutri", "dicasdanutri",
                  "nutricarolfaria", "patriciadavidson", "receitasdedietaa",
                  "treinoemcasaoficial",
                  # filões GLP-1/clínicas originais (já bem drenados)
                  "litisaude", "voysaude", "wefitoficiall", "wrhealthtelecare",
                  "medlevesaude", "manual.com.br", "mediquo.br"]

# Alvos avulsos pedidos (posts/reels específicos). Comentaristas entram na fila
# atrás da Queima Diária e à frente do resto.
# (reel DXm9XjwkVp_ desativado: extração de comentaristas precisa de inspeção
#  visual — só retornava perfis marcados/profissionais. Reativar quando ajustado.)
EXTRA_POSTS = []
EXTRA_ISCA = "reel_DXm9XjwkVp_"


def _queue_prio(q):
    """Prioridade de follow: Queima Diária > reel avulso > resto. Empate = score."""
    isca = q.get("isca", "")
    if isca == "queimadiaria":
        return 2
    if isca == EXTRA_ISCA:
        return 1
    return 0


def isca_pool():
    nac = [i for i in eng.ISCA_SOURCES["nacionais"] if i != "medlisaude"]
    return (PRIORITY_ISCAS
            + [i for i in nac if i not in PRIORITY_ISCAS]
            + eng.ISCA_SOURCES["regionais"])


def peek_isca(st):
    pool = isca_pool()
    return pool[st["isca_index"] % len(pool)]


def post_urls(page, isca):
    """URLs de posts (/p/ ou /reel/) do grid — rola pra carregar MUITOS.

    Se a isca começa com '#', vira busca por HASHTAG (/explore/tags/X/) — grid
    enorme de posts recentes de muita gente postando sobre o tema. Senão, perfil.
    """
    if isca.startswith("#"):
        url = f"https://www.instagram.com/explore/tags/{isca[1:]}/"
    else:
        url = f"https://www.instagram.com/{isca}/"
    if not goto(page, url):
        return []
    page.wait_for_timeout(2500)  # deixa o grid renderizar ANTES de medir (evita break-cedo)
    last, stable = -1, 0
    for i in range(28):
        try:
            page.mouse.wheel(0, 3200)
            page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        except Exception:
            pass
        page.wait_for_timeout(1100)
        try:
            n = page.eval_on_selector_all("a[href*='/p/'], a[href*='/reel/']", "e=>e.length")
        except Exception:
            n = 0
        if n > last:
            last, stable = n, 0
        elif i >= 3:           # só permite parar após algumas rodadas (grid já tentou carregar)
            stable += 1
            if stable >= 3:
                break
    try:
        hrefs = page.eval_on_selector_all(
            "a[href*='/p/'], a[href*='/reel/']",
            "els => els.map(e => e.getAttribute('href'))",
        )
    except Exception:
        return []
    seen, out = set(), []
    for h in hrefs:
        if h and ("/p/" in h or "/reel/" in h):
            full = "https://www.instagram.com" + h if h.startswith("/") else h
            if full not in seen:
                seen.add(full)
                out.append(full)
    return out


COMMENT_SCROLLS = int(os.environ.get("IG_COMMENT_SCROLLS", "40"))


def _load_all_comments(page):
    """Carrega TODOS os comentários: clica 'carregar mais' + rola o container interno.

    O post do IG guarda os comentários num <div> rolável próprio (não na janela)
    e atrás de botões '+' de carregar mais. Rolar só a janela pega apenas os
    primeiros. Aqui clicamos os botões e rolamos o container até estabilizar.
    """
    last, stable = -1, 0
    for _ in range(COMMENT_SCROLLS):
        # 1) clica todos os botões de carregar mais comentários / ver respostas
        try:
            btns = page.locator(
                "svg[aria-label*='arregar'], svg[aria-label*='ore comment'], "
                "button:has-text('Ver mais comentários'), "
                "button:has-text('Ver todos os comentários'), "
                "button:has-text('Ver respostas'), "
                "span:has-text('Ver mais comentários')"
            )
            for i in range(min(btns.count(), 8)):
                try:
                    btns.nth(i).click(timeout=1500)
                    page.wait_for_timeout(250)
                except Exception:
                    pass
        except Exception:
            pass
        # 2) rola o container interno de maior altura rolável (fallback: a janela)
        try:
            page.evaluate(
                "() => {"
                " let best=null,bh=0;"
                " for (const el of document.querySelectorAll('div')){"
                "  const oy=getComputedStyle(el).overflowY;"
                "  if((oy==='auto'||oy==='scroll')&&el.scrollHeight>el.clientHeight+200&&el.scrollHeight>bh){bh=el.scrollHeight;best=el;}"
                " }"
                " if(best) best.scrollTop=best.scrollHeight;"
                " window.scrollTo(0, document.body.scrollHeight);"
                "}"
            )
        except Exception:
            pass
        page.wait_for_timeout(900)
        # 3) para quando a contagem de links não cresce por 3 rodadas seguidas
        try:
            n = page.eval_on_selector_all("a[href^='/']", "e=>e.length")
        except Exception:
            n = 0
        if n <= last:
            stable += 1
            if stable >= 3:
                break
        else:
            stable, last = 0, n


def commenters(page, post_url, isca):
    """Usernames que comentaram no post/reel. Rola pra carregar TODOS (lazy-load)."""
    is_reel = "/reel/" in post_url
    if not goto(page, post_url):
        return []
    page.wait_for_timeout(1500)
    # Reels: o painel de comentários costuma vir fechado — abre clicando no ícone.
    if is_reel:
        for sel in ("svg[aria-label='Comentar']", "svg[aria-label='Comment']",
                    "[aria-label='Comentar']", "[aria-label='Comment']"):
            try:
                ic = page.locator(sel).first
                if ic.count() > 0:
                    ic.click(timeout=2500)
                    page.wait_for_timeout(1600)
                    break
            except Exception:
                pass
    _load_all_comments(page)
    try:
        hrefs = page.eval_on_selector_all(
            "a[href^='/']",
            "els => els.map(e => e.getAttribute('href'))",
        )
    except Exception:
        hrefs = []
    users, seen = [], set()
    for h in hrefs or []:
        m = re.match(r"^/([A-Za-z0-9._]+)/?$", h or "")
        if not m:
            continue
        u = m.group(1)
        if u in NON_USER or u == isca or u in seen:
            continue
        seen.add(u)
        users.append(u)
    # pareia cada @ com o texto do comentário (linha após o @ no innerText)
    try:
        body = page.locator("main").first.inner_text(timeout=6000)
    except Exception:
        body = ""
    lines = [ln.strip() for ln in body.splitlines()]
    first_idx = {}
    for i, ln in enumerate(lines):
        if ln and ln not in first_idx:
            first_idx[ln] = i
    pairs = []
    for u in users:
        text = ""
        i = first_idx.get(u)
        if i is not None and i + 1 < len(lines):
            cand = lines[i + 1]
            if cand and cand != u and not META_RE.search(cand):
                text = cand
        pairs.append({"username": u, "text": text})
    # Reel: precisão alta — só conta quem TEM texto de comentário pareado
    # (evita marcados/sugeridos/curtidores que poluem a página do reel).
    if is_reel:
        pairs = [p for p in pairs if p["text"]]
    return pairs


def likers(page, post_url, isca):
    """Curtidores do post (URL direta /liked_by/). Sem texto → intenção FRIO."""
    url = post_url.rstrip("/") + "/liked_by/"
    if not goto(page, url):
        return []
    last = -1
    for _ in range(12):
        try:
            n = page.eval_on_selector_all("a[href^='/']", "e=>e.length")
        except Exception:
            n = 0
        if n == last:
            break
        last = n
        try:
            page.mouse.wheel(0, 2500)
        except Exception:
            pass
        page.wait_for_timeout(900)
    try:
        hrefs = page.eval_on_selector_all("a[href^='/']", "e=>e.map(x=>x.getAttribute('href'))")
    except Exception:
        hrefs = []
    out, seen = [], set()
    for h in hrefs or []:
        m = re.match(r"^/([A-Za-z0-9._]+)/?$", h or "")
        if not m:
            continue
        u = m.group(1)
        if u in NON_USER or u == isca or u in seen:
            continue
        seen.add(u)
        out.append({"username": u, "text": ""})
    return out


def _capture_post(page, purl, isca, st, followed_set, queued_set):
    """Captura comentaristas (+ curtidores em posts) de UM post pra fila + lista. Retorna qtd nova."""
    cands = [(c["username"], c["text"]) for c in commenters(page, purl, isca)]
    if "/reel/" not in purl:   # reel: só quem COMENTOU (sem curtidores)
        cands += [(c["username"], "") for c in likers(page, purl, isca)]
    n = 0
    for u, txt in cands:
        if u in followed_set or u in queued_set:
            continue
        intent = eng.score_intent(txt)
        if intent["tier"] == "DESCARTE":   # spam/promo → descarta
            continue
        st["queue"].append({"u": u, "isca": isca, "text": txt,
                            "tier": intent["tier"], "score": intent["score"]})
        queued_set.add(u)
        n += 1
        append_lead({"handle": u, "full_name": "", "source_isca": isca,
                     "status": "captured", "email": "", "phone": "",
                     "followers": "", "comment": txt, "intent_tier": intent["tier"],
                     "at": datetime.now().isoformat(timespec="seconds")})
    return n


def extract_contacts(page, text):
    """Email/telefone públicos (conta business/creator) via links ou bio."""
    email, phone = "", ""
    try:
        mt = page.eval_on_selector_all("a[href^='mailto:']", "e=>e.map(x=>x.getAttribute('href'))")
        if mt:
            email = mt[0].replace("mailto:", "").split("?")[0]
        tl = page.eval_on_selector_all("a[href^='tel:']", "e=>e.map(x=>x.getAttribute('href'))")
        if tl:
            phone = tl[0].replace("tel:", "")
    except Exception:
        pass
    if not phone:
        try:
            wa = page.eval_on_selector_all(
                "a[href*='wa.me'], a[href*='api.whatsapp'], a[href*='whatsapp.com']",
                "e=>e.map(x=>x.getAttribute('href'))")
            for w in wa or []:
                mm = re.search(r"(\d{10,13})", w or "")
                if mm:
                    phone = mm.group(1)
                    break
        except Exception:
            pass
    if not email:
        m = EMAIL_RE.search(text)
        if m:
            email = m.group(0)
    if not phone:
        m = PHONE_RE.search(text)
        if m:
            phone = m.group(0)
    return email, phone


def profile_ok_and_follow(page, username, isca, comment="", tier=""):
    """Abre perfil, extrai dados/contato, SALVA na lista, e segue se passar no filtro."""
    if not goto(page, f"https://www.instagram.com/{username}/"):
        return None
    try:
        text = page.locator("main").first.inner_text(timeout=8000)
    except Exception:
        try:
            text = page.locator("body").inner_text(timeout=5000)
        except Exception:
            text = ""
    # nome: og:title é confiável ("Nome (@user) • ...")
    full_name = ""
    try:
        og = page.eval_on_selector("meta[property='og:title']", "e=>e.getAttribute('content')")
        if og and " (@" in og:
            full_name = og.split(" (@")[0].strip()
    except Exception:
        pass
    if not full_name:  # fallback: 2ª linha do texto do perfil
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        if len(lines) >= 2 and lines[0].lower().lstrip("@") == username.lower():
            c = lines[1]
            if not re.search(r"seguidores|posts|seguindo", c.lower()):
                full_name = c
    email, phone = extract_contacts(page, text)
    # seguidores
    followers, foll_val = "", None
    mfoll = re.search(r"([\d.,]+)\s*(mil|mi|m)?\s*seguidores", text.lower())
    if mfoll:
        followers = mfoll.group(0)
        try:
            foll_val = float(mfoll.group(1).replace(".", "").replace(",", ".")) * (1000 if mfoll.group(2) else 1)
        except ValueError:
            pass
    try:
        verified = page.locator("svg[aria-label*='erific']").count() > 0
    except Exception:
        verified = False

    # filtro de qualidade + persona + tentativa de follow
    gender = likely_female(full_name)
    if gender is None:
        gender = gender_from_handle(username)
    # já segue a Veera? não faz sentido seguir (já está no nosso radar/funil)
    ja_segue_veera = bool(re.search(r"segue voc[êe]", text[:400].lower()))
    if ja_segue_veera:
        status = "skip_ja_segue_veera"
    elif verified or PRO_RE.search(text[:600]) or HANDLE_PRO_RE.search(username):
        status = "skip_pro"
    elif gender is False:
        status = "skip_male"          # persona = mulher; pula homem
    elif tier == "FRIO" and gender is not True:
        status = "skip_lowsignal"     # curtidor sem intenção + gênero incerto → não gasta follow
    elif foll_val and foll_val > 50000:
        status = "skip_influencer"
    else:
        try:
            btn = page.get_by_role("button", name=re.compile(r"^Seguir( de volta)?$"))
            if btn.count() == 0:
                status = "no_button"  # já seguindo / sem botão
            else:
                btn.first.click(timeout=6000)
                page.wait_for_timeout(1800)
                try:
                    after = page.locator("main").first.inner_text(timeout=5000)
                except Exception:
                    after = ""
                # 🚨 trava: IG mostra "Ação bloqueada / Tente novamente mais tarde"
                # ANTES de banir. Se aparecer, abortamos a esteira inteira.
                try:
                    full_page = page.locator("body").inner_text(timeout=3000)
                except Exception:
                    full_page = after
                if BLOCK_RE.search(after) or BLOCK_RE.search(full_page):
                    status = "BLOCKED"
                else:
                    status = "Solicitado" if "Solicitado" in after else (
                        "Seguindo" if "Seguindo" in after else "followed")
        except Exception as e:
            log(f"  follow @{username} erro: {e}")
            status = "error"

    append_lead({
        "handle": username, "full_name": full_name, "source_isca": isca,
        "status": status, "email": email, "phone": phone, "followers": followers,
        "comment": comment, "intent_tier": tier,
        "at": datetime.now().isoformat(timespec="seconds"),
    })
    return status


def run():
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, headless=False, viewport={"width": 1280, "height": 820},
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        # login (reusa perfil; se não logado, espera você logar na janela)
        goto(page, "https://www.instagram.com/")
        if not is_logged_in(ctx):
            log(">>> Faça login NA JANELA (usuário, senha, 2FA WhatsApp). Aguardando...")
            for _ in range(150):
                if is_logged_in(ctx):
                    break
                time.sleep(2)
        if not is_logged_in(ctx):
            log("✗ Não logou em 5 min. Encerrando.")
            ctx.close()
            return
        log("✅ Logado. Iniciando esteira visível (volume com cuidado).")

        # 🚨 não relançar pra dentro de um bloqueio ativo do IG
        if os.path.exists(BLOCK_FLAG):
            log("🚨 BLOCKED.flag presente — a conta levou alerta/bloqueio do IG. "
                "Esteira NÃO vai seguir. Aguarde o bloqueio expirar e remova "
                f"{BLOCK_FLAG} pra retomar. Encerrando.")
            ctx.close()
            return

        st = load_state()
        st.setdefault("queue", [])
        log(f"Tetos follow: {MAX_DAY}/dia, {MAX_HOUR}/hora · captura até fila={TARGET_QUEUE} · "
            f"silêncio {QUIET_START}h-{QUIET_END}h. Hoje: {st['day_count']}/{MAX_DAY}, fila: {len(st['queue'])}")

        while True:
            if st.get("date") != _today():
                # vira o dia: zera SÓ os contadores diários; preserva a memória
                # (followed/seen_posts/fila/isca) pra não re-seguir quem já seguimos.
                st["date"] = _today()
                st["day_count"] = 0
                st["hour"] = datetime.now().strftime("%Y-%m-%d %H")
                st["hour_count"] = 0
                save_state(st)
            if datetime.now().strftime("%Y-%m-%d %H") != st["hour"]:
                st["hour"] = datetime.now().strftime("%Y-%m-%d %H"); st["hour_count"] = 0

            # 🌙 Silêncio de madrugada: conta DORME (nem segue nem lê) = padrão humano.
            if in_quiet():
                log(f"🌙 Silêncio ({QUIET_START}h-{QUIET_END}h). Conta dormindo. "
                    f"Dia {st['day_count']}/{MAX_DAY}, fila {len(st['queue'])}.")
                save_state(st)
                time.sleep(1800)
                continue

            # ---- CAPTURA: enche a fila até TARGET, escrevendo CADA lead na lista ----
            captured = 0
            followed_set = set(st["followed"])
            queued_set = {q["u"] for q in st["queue"]}

            # Alvos avulsos pedidos (reel específico): captura agora, mas no follow
            # ficam ATRÁS da Queima Diária e à frente do resto (via _queue_prio).
            extra_pending = [p for p in EXTRA_POSTS if p not in st["seen_posts"]]
            if extra_pending and len(st["queue"]) < TARGET_QUEUE:
                for purl in extra_pending:
                    st["seen_posts"].append(purl)
                    captured += _capture_post(page, purl, EXTRA_ISCA, st, followed_set, queued_set)
                st["queue"].sort(key=lambda q: (_queue_prio(q), q.get("score", 0)), reverse=True)
                save_state(st)
                log(f"📥 reel avulso: +{captured} (fila {len(st['queue'])}, "
                    f"{len(st['seen_posts'])} posts vistos)")

            if len(st["queue"]) < TARGET_QUEUE:
                isca = peek_isca(st)
                urls = [u for u in post_urls(page, isca) if u not in st["seen_posts"]]
                if not urls:
                    st["isca_index"] += 1   # esgotou os posts desta isca → próxima
                    st["isca_dry"] = 0
                    save_state(st)
                    log(f"✅ @{isca} esgotada (todos posts vistos) → próxima isca")
                else:
                    # Adaptativo: se NÃO dá pra seguir agora (teto/hora ou silêncio),
                    # uso o tempo ocioso pra capturar mais posts (lista corre rumo a 2024).
                    # Se DÁ pra seguir, capturo só 1 post e volto logo a SEGUIR (intercala).
                    capped_now = (in_quiet() or st["day_count"] >= MAX_DAY
                                  or st["hour_count"] >= MAX_HOUR)
                    n_posts = 4 if capped_now else 1
                    isca_got = 0
                    for purl in urls[:n_posts]:
                        st["seen_posts"].append(purl)
                        isca_got += _capture_post(page, purl, isca, st, followed_set, queued_set)
                    captured += isca_got
                    # prioriza Queima Diária > reel avulso > resto; empate por intenção
                    st["queue"].sort(key=lambda q: (_queue_prio(q), q.get("score", 0)), reverse=True)
                    # ISCA SECA: 0 lead novo por 3 rodadas → avança mesmo com posts sobrando
                    # (impede ficar moendo conta gigante sem BR/já-seguidos, ex: mediquo.br)
                    if isca_got == 0:
                        st["isca_dry"] = st.get("isca_dry", 0) + 1
                        if st["isca_dry"] >= 3:
                            st["isca_index"] += 1
                            st["isca_dry"] = 0
                            log(f"⏭️  @{isca} seca (0 lead novo em 3 rodadas) → próxima isca")
                    else:
                        st["isca_dry"] = 0
                    save_state(st)
                    log(f"📥 @{isca}: +{isca_got} (fila {len(st['queue'])}/{TARGET_QUEUE}, "
                        f"{len(st['seen_posts'])} posts vistos)")

            # ---- FOLLOW: drena a fila no ritmo seguro (começa assim que há leads) ----
            done = 0
            can_follow = (not in_quiet()) and st["day_count"] < MAX_DAY and st["hour_count"] < MAX_HOUR
            if can_follow:
                while st["queue"] and done < BATCH and st["day_count"] < MAX_DAY and st["hour_count"] < MAX_HOUR:
                    item = st["queue"].pop(0)
                    u = item["u"]
                    if u in set(st["followed"]):
                        continue
                    status = profile_ok_and_follow(page, u, item["isca"],
                                                   item.get("text", ""), item.get("tier", ""))
                    # 🚨 bloqueio/alerta do IG → para TUDO na hora (antes do ban)
                    if status == "BLOCKED":
                        st["queue"].insert(0, item)  # devolve o lead não consumido
                        save_state(st)
                        with open(BLOCK_FLAG, "w", encoding="utf-8") as bf:
                            bf.write(datetime.now().isoformat(timespec="seconds"))
                        log("🚨🚨🚨 ALERTA/BLOQUEIO do Instagram detectado em @"
                            f"{u}. INTERROMPENDO a esteira AGORA. Conta em descanso. "
                            "Remova leads/_cache/BLOCKED.flag só após o bloqueio expirar.")
                        return
                    if status in ("Seguindo", "Solicitado", "followed"):
                        st["day_count"] += 1; st["hour_count"] += 1
                        st["followed"].append(u); done += 1
                        log(f"  ✓ seguiu @{u} [{status}] {item.get('tier','')} — {st['day_count']}/{MAX_DAY}")
                        save_state(st)
                        # paça SÓ os follows reais (ação que conta p/ ban); skips são rápidos
                        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
                    else:
                        if status:
                            log(f"  · @{u}: {status}")
                        save_state(st)
                        time.sleep(random.uniform(3, 7))   # perfil pulado: pausa curta
            save_state(st)

            # ritmo: captura agressiva enquanto fila < target; pausa de verdade pós-follow
            if len(st["queue"]) < TARGET_QUEUE:
                gap = random.uniform(15, 45)
            elif done:
                gap = random.uniform(600, 1000)
            else:
                gap = random.uniform(120, 240)
            mode = "🌙 silêncio" if in_quiet() else ("teto/dia" if st["day_count"] >= MAX_DAY else "ativo")
            log(f"Fila {len(st['queue'])}/{TARGET_QUEUE} · +{captured} cap · {done} follow · {mode} · próx ~{int(gap)}s")
            time.sleep(gap)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        log("Encerrado (Ctrl-C). Estado salvo.")
