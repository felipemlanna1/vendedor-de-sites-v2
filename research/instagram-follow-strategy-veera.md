# Estratégia de Follow Assistido — Veera (Instagram)

> Pipeline de descoberta → scoring → follow assistido em lote, reaproveitando
> `instagram_lead_mcp.py`. Operação para a marca **Veera** (GLP-1 / emagrecimento).
> Status: ESTRATÉGIA (pré-implementação). Limites exatos de ação 2025-2026 ainda
> a validar antes de go-live (ver §7).

## 0. Princípio-mestre: otimização sob orçamento de API

O motor já impõe teto de **30 chamadas/sessão** + cooldown 1-3h. Isso é o gargalo,
não a quantidade de perfis no mundo. Logo a métrica que governa TODA decisão é:

```
eficiência = leads_qualificados_obtidos / chamadas_de_API_gastas
             (ponderado por risco-de-ban e exposição-LGPD)
```

Corolário: **não gastar chamada cara (perfil) com candidato fraco.** Separar
colheita barata (1 chamada → muitos candidatos) de validação cara (1 chamada → 1 perfil).
O grosso do orçamento vai para o FOLLOW, não para perfilar todo mundo.

## 1. Guardrail LGPD (bloqueante — regra do próprio projeto)

Veera = software/marketplace de saúde. Listar "pessoas que engajam com conteúdo de
emagrecimento" infere condição de saúde = **dado sensível (art. 11 LGPD)**.

Política de minimização (obrigatória):
- Persistir só: `username`, `fonte_do_sinal` (post X), `intent_score` transitório, `followed (s/n)`, `data`.
- **NÃO** construir dossiê clínico durável por pessoa. A inferência de interesse em
  saúde é operacional e descartável após a ação.
- **Zero DM clínico não solicitado.** Follow é toque público leve; abordagem fria
  sobre saúde vira propaganda médica + tratamento de dado sensível sem base legal.
- Conversão acontece pelo retorno DELES ao perfil, não por abordagem.

## 2. Fontes-isca (semear a colheita)

### Concorrentes nacionais (volume — audiência ampla BR)
```
@voysaude          VOY        ~113k   líder share-of-voice
@litisaude         Liti       ~102k   app + jornada, forte em conteúdo
@wefitoficiall     WeFit      ~49k    GPS pós-GLP-1, +40
@wrhealthtelecare  WR Health  verif.  protocolo online manipulado
@medlisaude        Medli      verif.  conecta a profissionais, ticket baixo
@medlevesaude      Medleve    verif.  consulta por mensagem
@mediquo.br        MediQuo    ~5k     telessaúde geral + receita
@manual.com.br     Manual     grande  referência de funil (multi-vertical masc.)
```
Lev/LevClick: @ não confirmado (verificar in-app). MEDVI (@medvi) = referência de
modelo (US), não concorrente BR.

### Clínicas regionais Sul/Sudeste (geo-precisão — audiência local, perfil pequeno)
31 perfis mapeados, viés <30k seguidores. Comentaristas destes JÁ vêm geo-filtrados
para a área de atendimento → maior conversão por follow.

```
SC: @emagrecentro.joinville @dra.candidatonial @endocrino.gabriela @dra.juliaappel @iced.joinville
PR: @dricorpusemagrecimento @clinica_soulleve @drapatriciapeschel @drasilviasirottimeurer @ubirajara.endocrino
RS: @dracamilaperlinramos @emagreseeportoalegre.zs @hauxcliniccaxiasdosul @clinicagabrielli @oficialpesomenor
SP: @dralorenabalestra @clinicawesen @drgustavo.oliveiralima @drmarcelo.rosa @magrasscampinas
MG: @dramarinacosta.endocrino @droctaviano_cruz @drasabrinabarros @dr.felipe.lemos
ES: @hirlenaendocrino @drvictormarques.nutrologo @endocrino.octavio @clinicaemagresim
RJ: @draximene.endocrino @drapriscillamartins @drcaiomaximo @vivareemagrecimento
```
> Contagem de seguidores marcada "verificar" precisa de checagem in-app antes de priorizar.
> A própria estrutura (`instagram_get_profile`) faz isso com 1 chamada por perfil.

## 3. Ranking de táticas por eficiência

| # | Tática | Método | Rende por chamada | Qualidade | Ban | Veredito |
|---|--------|--------|-------------------|-----------|-----|----------|
| A | **Comentaristas de post-isca nacional** | `media_comments` | 20-100 users **+ texto** | média (ampla BR) | baixo | 🥇 topo de funil, volume |
| B | **Comentaristas de clínica regional** | `media_comments` | 2-15 users + texto | alta (geo) | baixo | 🥇 conversão, geo-precisão |
| C | Curtidores | `media_likers` | muitos users, **sem texto** | média | médio | reforço (IG trunca posts grandes) |
| D | Seguidores de página | `user_followers` | muitos, throttle pesado | alta se página pequena | **alto** | só clínica pequena, último recurso |
| E | Contas similares (chain) | `fbsearch_suggested_profiles` | quase grátis, compõe | média | baixo | força-multiplicadora contínua |
| — | Salvaram / compartilharam | — | — | — | — | ❌ impossível (privado na plataforma) |

**Decisão estratégica:** espinha dorsal = **A + B (comentaristas)**. Comentário é o
único sinal que o IG entrega limpo COM texto de intenção, em 1 chamada. Nacional para
volume, regional para geo. C entra como reforço de confiança; D só em página pequena;
E roda de fundo pra expandir tanto a lista de iscas quanto os candidatos.

## 4. Camada de intenção (local, ZERO API)

O texto do comentário já vem de graça na colheita. Pontuar localmente (regex, sem
chamada) ANTES de gastar chamada de perfil:

- **Forte (+3):** "quanto custa", "valor", "preço", "como funciona", "tem em [cidade]",
  "me chama", "quero", "preciso", "como faço", pergunta direta.
- **Médio (+1):** "queria", "será que funciona", "to precisando", "😩😢", relato pessoal.
- **Fraco (0):** só emoji ("😍🔥"), "linda", elogio genérico.
- **Negativo (descartar):** spam, venda concorrente, "fake", crítica.

Só os candidatos com intenção Forte/Médio sobem para validação de perfil (§5).

## 5. Sequência de funil (respeita o orçamento)

```
Stage 0 — COLHEITA (barato): media_comments dos posts-isca → usernames + texto.
          Score de intenção LOCAL (zero API). Dedup contra cache de visitados.
          1 chamada rende dezenas de candidatos já pré-filtrados.

Stage 1 — VALIDAÇÃO (seletivo, 1 chamada/perfil): analyze_profile SÓ no topo
          da fila de intenção. Gasta chamada cara só no que promete.
          Sai score QUENTE/MORNO/FRIO (reusa scoring existente).

Stage 2 — FOLLOW (1 chamada/follow): instagram_follow nos QUENTE, em LOTE
          aprovado por você, no ritmo conservador (delay 8-15s), parando no
          teto de sessão e entrando em cooldown automático.

Stage 3 — LOOP: quem segue de volta / interage → semente p/ similar accounts
          (expande candidatos E lista de iscas regionais).
```

Resultado: ~80-90% do orçamento de API vai para colheita barata + follow, não para
perfilar todo mundo. É isso que faz o pipeline sobreviver ao rate-limit.

## 6. Plano operacional da conta (anti-ban)

### ⚠️ Realidade 2026 (crítico — muda o jogo)
Pesquisa de jun/2026 mudou o risco para PIOR. Por isso o modo é **lote assistido, nunca
daemon infinito**:
- **Ban wave "Account Integrity" ATIVA na primavera 2026** mirando automação, contas
  vinculadas e crescimento rápido. Brasil foi atingido (Olhar Digital/CNN BR, mai/2026).
- **Detecção comportamental por IA virou camada primária** (Conbersa, 27/mai/2026):
  fingerprint de device "limpo" NÃO basta — ritmo de scroll, timing de tap, duração de
  sessão e diversidade de consumo disparam enforcement sozinhos. Bot constante 24/7 é
  exatamente o padrão que essa camada pega.
- **Correlação cross-app Meta** (FB/IG/WhatsApp compartilham fingerprint): flag num app
  eleva escrutínio nos outros. Mais um motivo pra conta secundária isolada.
- **"Follow churn" (seguir/desseguir os mesmos) é detectado** com enforcement acelerado
  (FeedFlux, 2026). → não fazer unfollow em massa.
- **instagrapi frágil em 2026:** TLS fingerprinting faz login/lookup retornar **429**
  (issue #2489, 12/05/2026) e há **403 no login** (#2582, 04/06/2026); o fix de TLS
  (curl-impersonate) **não foi mergeado** até a 2.8.8 (05/06/2026). Sessão já persistida
  reduz o problema, mas relogin do zero quebra. Os métodos que usamos (media_comments,
  media_likers, user_medias, user_follow) **não** estão reportados quebrados em 2026.

### Números 2026 (estimativas de mercado, Meta não publica)
- **Conta NOVA:** 10-30 follows/dia, ~10/hora, ramp gradual (Metricool 21/jan/2026; FeedFlux 2026).
- **Conta AQUECIDA:** ~100-150 follows/dia; teto duro da conta = 7.500 seguindo.
- Código já reflete: default **8/sessão, 25/dia** (env-tunável só com conta aquecida).

- **Usar conta SECUNDÁRIA**, nunca a @veera oficial (risco assumido fica no descartável).
- **Device estável** por conta. NÃO rotacionar fingerprint da mesma conta — isso
  ACELERA challenge/ban (device "trocando de cara" é red flag), não evita.
- **Warm-up** conta nova: começar read-heavy, subir volume "over days, not minutes"
  (doc oficial instagrapi). Rampa ~10-20 follows/dia semana 1 → ~50-70/dia ao longo
  de ~4 semanas (faixa de mercado, *incerto*).
- **Conta aquecida:** ~100-150 follows/dia (faixa de mercado 2026, *incerto*); teto duro
  da conta = 7.500 seguindo.
- **Teto de requests TOTAL** importa, não só follows: há relato de bloqueio acima de
  ~400 requests/dia (instagrapi discussion #1232). Leituras (comentaristas/curtidores)
  contam pro volume. Por isso o funil §5 economiza chamada de perfil.
- **Device estável** confirmado como crítico: `Client()` gera fingerprint novo a cada
  vez; sem persistir `dump_settings`/`load_settings`, cada login parece um Android novo
  no mesmo IP e cai em challenge em 2-3 tentativas. **Rotacionar fingerprint AUMENTA o
  ban**, não reduz (doc oficial Best Practices + instagrapi.com guide). O código já
  persiste sessão em `ig_session.json`.
- **Ratio leitura/ação:** doc manda "start read-heavy before write-heavy". Intercalar.
- **Higiene follow/unfollow:** não fazer mass-unfollow (write action sujeita ao mesmo
  cuidado; relatos de block). Se limpar, devagar.
- O código impõe 30 chamadas/sessão + cooldown 1-3h + **tetos de follow** (10/sessão,
  40/dia por padrão, env-tunáveis) → bursts pequenos por natureza, bem abaixo dos ~400/dia.

> Fontes: instagrapi Best Practices (subzeroid.github.io), discussions #1232/#1536,
> instagrapi.com guide. Maintainer não publica números oficiais — faixas marcadas
> *incerto* vêm de relatos de mercado. Defaults do código são conservadores de propósito.

## 7. Pendências antes do go-live

1. ~~Validar limites de ação reais 2025-2026 do `instagrapi`~~ ✅ **FEITO** (ver §6 +
   fontes). Achado-chave: device estável é crítico, ~400 requests/dia é o teto total,
   sem número oficial de follows/dia (defaults conservadores no código).
2. Confirmar in-app os @ marcados "verificar" e as contagens de seguidores
   (`instagram_get_profile`, 1 chamada cada).
3. **Definir e logar a conta operadora (secundária)** — `instagram_login` 1x pra
   gerar/persistir `ig_session.json`. NUNCA a @veera oficial.
4. Revisão da política de retenção LGPD (§1) — assinar com a tese de minimização.
5. Smoke real com 1 isca: `instagram_harvest_isca("voysaude")` →
   `instagram_follow_batch(dry_run=true)` → revisar preview → `dry_run=false`.

## 9. Fluxo de uso (operação diária)

```
1. instagram_check_cooldown            # libera?
2. instagram_login(user, pass)         # conta secundária, 1x persiste sessão
3. instagram_list_isca_sources         # ver iscas (zero API)
4. instagram_harvest_isca("voysaude")  # colhe comentaristas → fila (Stage 0)
   instagram_harvest_isca("litisaude") # repetir em N iscas até ~teto de sessão
5. instagram_queue_stats               # ver fila por intenção (zero API)
6. instagram_follow_batch(dry_run=true)# PREVIEW de quem seria seguido
7. instagram_follow_batch(dry_run=false, limit=10)  # executa lote, para no teto
8. instagram_logout                    # salva cooldown
```
Stage 3 (loop): `instagram_expand_isca("dricorpusemagrecimento")` p/ achar novas
clínicas regionais → revisar → adicionar ao `ISCA_SOURCES`.

## 8. Build (o que adicionar ao instagram_lead_mcp.py)

- `instagram_collect_commenters(media, amount)` → usernames + texto (Stage 0).
- `score_intent(text)` → função pura Python, zero API (§4).
- `instagram_collect_likers(media)` → reforço secundário (Stage 0, opcional).
- fila priorizada por intenção (reusa padrão CSV + cache de visitados).
- `instagram_follow(username)` → passa por `_anti_ban_delay` + `_check_rate_limit` + cooldown.
- config `ISCA_SOURCES` (nacionais + 31 regionais).
- `expand_isca_via_similar(seed)` → cresce a lista de clínicas sozinho (Stage 3).
