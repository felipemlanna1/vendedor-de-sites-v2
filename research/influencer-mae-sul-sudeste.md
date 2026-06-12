# Captação: Influencers Maternas — Sul + Sudeste (8k–50k seguidores)

> Modo **influencer** do lead-finder. Diferente do modo padrão (vender site para
> negócio), aqui o alvo é **criadora de conteúdo**. O scoring é praticamente
> invertido em relação ao padrão.

## ESCOPO AMPLIADO (meta 150)

A partir de 2026-05-28, o nicho foi **ampliado além de mãe/família** para qualquer
criadora que atinja o mesmo público (**mulher ~35–50, Sul/Sudeste, 5K–150K**),
com duas condições rígidas:
- **Só PESSOAS** — nada de empresas, marcas, lojas, portais, guias ou agregadores.
- **NÃO profissionais da saúde** — excluir médica, psicóloga, nutricionista,
  dentista, fisioterapeuta, enfermeira, terapeuta clínica, personal/educador físico.

Nichos adicionais aceitos: casa & decoração, organização, moda/estilo 40+,
beleza madura, lifestyle feminino, culinária/receitas caseiras, fé/vida cristã,
casamento/relacionamento, viagem (família/casal), finanças pessoais domésticas,
empreendedorismo feminino (a pessoa, não a empresa), pets, humor/cotidiano,
bem-estar NÃO-clínico (autoconhecimento, espiritualidade leve).

## Alvo (ICP)

| Critério | Regra | Como verificar |
|---|---|---|
| Seguidores | **5.000 a 150.000** (gate rígido — ampliado do alvo original 8–50K p/ destravar volume; cliente filtra a faixa fina depois) | snippet do Google ("28K followers") ou perfil |
| Nicho | maternidade / família / mãe | bio + conteúdo |
| Gênero | **mulher** | foto de perfil + bio + nome |
| Idade | **35–50 anos** (inferida) | foto + bio ("mãe de adolescentes", idade citada, filhos crescidos) |
| Região | **Sul + Sudeste** | cidade/estado citado na bio ou conteúdo |
| Tipo de conta | criadora pessoal (NÃO loja/marca/meme/agregador) | bio, ausência de catálogo |

## Palavras-chave de nicho (bio materna)

```
mãe, mamãe, maternidade, "maternidade real", maternagem, "vida de mãe",
"rotina materna", "rotina com filhos", "mãe de", "dicas para mães",
"mãe de menino", "mãe de menina", "mãe de adolescente", família,
"criação com afeto", "criação respeitosa", gestante, puérpera,
amamentação, "introdução alimentar", "desenvolvimento infantil",
"mãe solo", "mãe atípica", "mãe de primeira viagem", "mãe real"
```

> Para idade 35–50: priorizar sinais de **filhos mais velhos** ("mãe de
> adolescente", "mãe de 3", "filhos crescidos") e termos de mulher madura
> ("redescobrindo-se", "depois dos 40", "maternidade tardia"). Evitar
> "primeira gestação"/"recém-nascido" puro, que tende a faixa 25–34.

## Regiões e cidades (variações de busca)

### Sul
- **PR**: Curitiba (cwb), Londrina, Maringá, Cascavel, Ponta Grossa
- **SC**: Florianópolis (floripa), Joinville, Blumenau, Itajaí, Balneário Camboriú (bc), Chapecó
- **RS**: Porto Alegre (poa), Caxias do Sul, Pelotas, Santa Maria, Canoas, Novo Hamburgo

### Sudeste
- **SP**: São Paulo (sp / sampa), Campinas, Ribeirão Preto, Santos, São José dos Campos, Sorocaba, Jundiaí
- **RJ**: Rio de Janeiro (rj), Niterói, Petrópolis, Nova Iguaçu
- **MG**: Belo Horizonte (bh / beaga), Uberlândia, Juiz de Fora, Contagem
- **ES**: Vitória, Vila Velha, Serra

## Matriz de queries (Google — `site:instagram.com`)

Padrão: `site:instagram.com "<keyword materna>" "<cidade>"`

Exemplos por cidade (replicar para todas):
```
site:instagram.com "maternidade real" "curitiba"
site:instagram.com "mãe de" "curitiba"
site:instagram.com "maternagem" "porto alegre"
site:instagram.com "vida de mãe" "florianópolis"
site:instagram.com "rotina com filhos" "são paulo"
site:instagram.com "mãe de adolescente" "belo horizonte"
site:instagram.com "criação respeitosa" "campinas"
site:instagram.com "maternidade" "niterói"
```

Variações úteis:
```
"mães de <cidade>"          (grupos/hashtags locais)
"#maternidade<cidade>"      (ex: #maternidadecuritiba)
"mãe blogueira <cidade>"
"influenciadora materna <cidade>"
```

## Descoberta em cadeia (o que escala para 100)

Depois de confirmar ~10 sementes boas, usar **perfis similares** do Instagram
(seta ao lado de "Seguir") para expandir. O algoritmo do IG agrupa criadoras do
mesmo nicho/região — é a forma mais rápida e segura de chegar a 100 sem ban.

## Scoring — MODO INFLUENCER

### Gate rígido (reprova = DESCARTE)
- `followers < 8000` OU `followers > 50000` → DESCARTE
- conta de loja / marca / meme / agregador / podcast-only → DESCARTE
- nicho não-materno → DESCARTE
- região fora de S/SE (confirmada) → DESCARTE

### Score (ordena os aprovados, 0–10)
```
+3  região S/SE confirmada na bio (cidade/UF explícita)
+2  sinais fortes de idade 35–50 (filho adolescente, "depois dos 40", etc.)
+2  faixa "sweet spot" 12k–35k (micro engajada)
+1  tem e-mail/contato na bio (facilita abordagem)
+1  postou nos últimos 30 dias (conta ativa)
+1  nicho materno explícito + linguagem de mulher (não marca)
```

### Classificação
- `score >= 7` → **QUENTE** (lead ideal)
- `score >= 4` → **MORNO**
- senão → **REVISAR** (entra na fila de curadoria manual)

### Regra de curadoria idade/gênero (decisão do cliente)
> Para **cada perfil em dúvida** quanto a idade (35–50) ou gênero (mulher),
> NÃO descartar silenciosamente: marcar `status=REVISAR` **e buscar +2
> candidatos** para repor o ritmo até a meta de 100.

## Saída
- CSV: `leads/influencers_mae_sul_sudeste.csv`
- Colunas: ver header do CSV.
