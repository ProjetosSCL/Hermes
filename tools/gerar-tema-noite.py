#!/usr/bin/env python3
"""
Gera src/design-system/theme-noite.css: a camada escura ("Noite") do Hermes.

Por que gerar? O app usa a mesma cor para papéis opostos (ex.: emerald-800 é texto num selo claro
e fundo num bloco escuro). Então cada classe de cor (text-*, bg-*, border-*, ring-*, from/via/to-*)
é mapeada separadamente. Rode de novo se surgirem classes de cor novas:
    python3 tools/gerar-tema-noite.py
"""
import re, glob, collections, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
P = ':root[data-theme="stone"][data-mode="noite"]'

# ---------------- paleta escura ----------------
# fundo (bg-*)
BG = {
 'slate':   {50:'#0C120E',100:'#141C16',200:'#1B261D',300:'#263229',400:'#4A5C4E',500:'#6B7F70',600:'#2A3A2E',700:'#1B261D',800:'#0B110D',900:'#0B110D',950:'#050805'},
 'emerald': {50:'#0D2014',100:'#123020',200:'#1A4A2C',300:'#2A7A46',400:'#00D700',500:'#00D700',600:'#00D700',700:'#2BE646',800:'#0B4020',900:'#072B15',950:'#03170B'},
 'amber':   {50:'#261C08',100:'#382A0B',200:'#5A4210',300:'#8A6516',400:'#F5B301',500:'#F5B301',600:'#E2A000',700:'#C98900',800:'#8A6516',900:'#5A4210'},
 'red':     {50:'#2A1010',100:'#3B1616',200:'#5A2222',300:'#8A3030',400:'#FF6B6B',500:'#F0484C',600:'#DC3A40',700:'#C02F35',800:'#8A2428',900:'#5A1A1D'},
 'orange':  {50:'#2A1708',100:'#3B220C',200:'#5C3612',500:'#F28A1E',600:'#E07A10'},
 'sky':     {50:'#0B1C2A',100:'#102A3F',200:'#1D4468',500:'#3AA0F0',600:'#2B8EDB'},
 'blue':    {50:'#0B1C2A',100:'#102A3F',200:'#1D4468',500:'#3AA0F0',600:'#2B8EDB'},
 'purple':  {50:'#1E1530',100:'#2A1D44',200:'#3F2D66',500:'#9D7BFF',600:'#8B66F2'},
 'violet':  {50:'#1E1530',100:'#2A1D44',200:'#3F2D66',500:'#9D7BFF',600:'#8B66F2'},
 'teal':    {50:'#0A2422',100:'#103632',200:'#1A5750',500:'#2FC2B4',600:'#24ADA0'},
}
# texto (text-*)
TX = {
 'slate':   {50:'#F2F7F3',100:'#E6EEE8',200:'#CFDBD2',300:'#8FA195',400:'#7E9285',500:'#92A497',600:'#B0BFB4',700:'#CFDBD2',800:'#E6EEE8',900:'#F2F7F3',950:'#F4F8F5'},
 'emerald': {50:'#E2FFE9',100:'#DDFFE3',200:'#B4F5C2',300:'#7BEA94',400:'#2FE05A',500:'#2FE05A',600:'#3DE263',700:'#5BE878',800:'#7BEC92',900:'#9AF0AC',950:'#B6F5C3'},
 'amber':   {300:'#FCD34D',400:'#FBBF24',500:'#F5B301',600:'#FBBF24',700:'#FBC94A',800:'#FCD34D',900:'#FDE68A',950:'#FEF3C7'},
 'red':     {300:'#FFA3A3',400:'#FF6B6B',500:'#FF6B6B',600:'#FF6B6B',700:'#FF8A8A',800:'#FFA3A3',900:'#FFBABA'},
 'orange':  {500:'#F5A04A',600:'#F5A04A',700:'#F7B067'},
 'sky':     {500:'#6CB8F5',600:'#6CB8F5',700:'#8FCBF8'},
 'blue':    {500:'#6CB8F5',600:'#6CB8F5',700:'#8FCBF8'},
 'purple':  {500:'#B79CFF',600:'#B79CFF',700:'#C8B4FF'},
 'violet':  {500:'#B79CFF',600:'#B79CFF',700:'#C8B4FF'},
 'teal':    {500:'#4FD1C5',600:'#4FD1C5',700:'#6FE0D5'},
}
# borda (border-*, ring-*, divide-*)
BD = {
 'slate':   {50:'rgba(255,255,255,.05)',100:'rgba(255,255,255,.07)',200:'rgba(255,255,255,.10)',300:'rgba(255,255,255,.16)',400:'rgba(255,255,255,.26)',500:'rgba(255,255,255,.34)',600:'rgba(255,255,255,.42)',700:'rgba(255,255,255,.5)',800:'rgba(255,255,255,.6)',900:'rgba(255,255,255,.7)'},
 'emerald': {100:'#1B4B2C',200:'#22643A',300:'#2F8A4F',400:'#00D700',500:'#00D700',600:'#00D700',700:'#2BE646',800:'#0B4020'},
 'amber':   {100:'#382A0B',200:'#5A4210',300:'#7A5A14',400:'#F5B301',500:'#F5B301'},
 'red':     {100:'#3B1616',200:'#5A2222',300:'#7A2B2B',400:'#FF6B6B',500:'#F0484C',600:'#F0484C'},
 'orange':  {200:'#5C3612',300:'#7A4A18'},
 'sky':     {200:'#1D4468',300:'#2A5E8C'},
 'blue':    {200:'#1D4468',300:'#2A5E8C'},
 'purple':  {200:'#3F2D66'}, 'violet': {200:'#3F2D66'},
 'teal':    {200:'#1A5750'},
}
TABELA = {'bg':BG,'from':BG,'via':BG,'to':BG,'text':TX,'placeholder':TX,'stroke':TX,'fill':TX,'accent':TX,
          'border':BD,'ring':BD,'divide':BD,'outline':BD,'shadow':BG}

def mais_proximo(tab, passo):
    ks = sorted(tab)
    return tab[min(ks, key=lambda k: abs(k-passo))]

def com_alpha(cor, a):
    if a is None: return cor
    al = int(a)/100
    if cor.startswith('#'):
        r,g,b = int(cor[1:3],16), int(cor[3:5],16), int(cor[5:7],16)
        return f'rgba({r},{g},{b},{al:g})'
    m = re.match(r'rgba\((\d+),(\d+),(\d+),([\d.]+)\)', cor)
    if m: return f'rgba({m.group(1)},{m.group(2)},{m.group(3)},{float(m.group(4))*al:.3g})'
    return cor

PROP = {'placeholder':'color','bg':'background-color','text':'color','border':'border-color','divide':'border-color','stroke':'stroke','fill':'fill',
        'accent':'accent-color','outline':'outline-color'}
ESTADO = {'hover':':hover','focus':':focus','focus-visible':':focus-visible','active':':active','disabled':':disabled','focus-within':':focus-within'}

def esc(c): return re.sub(r'([:/.\[\]%#])', r'\\\1', c)

# ---------------- varre o código ----------------
toks = set()
for f in glob.glob(str(RAIZ/'src/**/*.tsx'), recursive=True):
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'(?<![\w-])((?:[a-z-]+:)*)(text|bg|border|ring|divide|from|to|via|fill|stroke|placeholder|accent|outline)-(slate|emerald|amber|red|sky|blue|purple|violet|orange|teal)-(\d{2,3})(?:/(\d+))?', s):
        toks.add(m.groups())

regras = []
for var, prop, pal, passo, alpha in sorted(toks, key=lambda t: (t[1],t[2],int(t[3]),t[0],t[4] or '')):
    if prop == 'selection': continue
    variantes = [v for v in var.rstrip(':').split(':') if v]
    # variantes de largura de tela (sm:, md:...) e outras: pula (cor raramente muda por tela)
    if any(v not in ESTADO and v != 'placeholder' for v in variantes): continue
    tab = TABELA[prop].get(pal)
    if not tab: continue
    cor = com_alpha(mais_proximo(tab, int(passo)), alpha)
    cls = f'{var}{prop}-{pal}-{passo}' + (f'/{alpha}' if alpha else '')
    sel = '.' + esc(cls)
    for v in variantes:
        if v in ESTADO: sel += ESTADO[v]
        elif v == 'placeholder': sel += '::placeholder'
    if prop == 'placeholder': sel += '::placeholder'
    if prop in ('from','via','to'):
        nome = {'from':'--tw-gradient-from','via':'--tw-gradient-via','to':'--tw-gradient-to'}[prop]
        corpo = f'{nome}:{cor}'
    elif prop == 'ring':
        corpo = f'--tw-ring-color:{cor}'
    elif prop == 'shadow':
        corpo = f'--tw-shadow-color:{cor}'
    elif prop == 'divide':
        sel = '.' + esc(cls) + ' > :not(:last-child)'
        corpo = f'border-color:{cor}'
    else:
        corpo = f'{PROP[prop]}:{cor}'
    regras.append(f'{P} {sel}{{{corpo}}}')

BRILHO = ['emerald-400','emerald-500','emerald-600','emerald-700','amber-400','amber-500','amber-600','amber-700']
BRILHO_SEL  = ', '.join(f'{P} .bg-{f}' for f in BRILHO)
BRILHO_TXT  = ', '.join(f'{P} .bg-{f}[class*="text-white"], {P} .bg-{f}[class*="text-slate-"], {P} .bg-{f}[class*="text-amber-"], {P} .bg-{f}[class*="text-emerald-"]' for f in BRILHO)
BRILHO_DESC = ', '.join(f'{P} .bg-{f} .text-white, {P} .bg-{f} svg' for f in BRILHO)
BRILHO_CHIP = ', '.join(f'{P} .bg-{f} [class*="bg-white/"]' for f in BRILHO)

CSS = f'''/* ===========================================================================
   TEMA NOITE (modo escuro): vale com  <html data-theme="stone" data-mode="noite">.
   Camada por cima do Stone: mantém cabeçalho em pílula, menu lateral e cantos arredondados,
   e troca as cores por um "centro de operações" quase preto com verde Stone como único acento.
   Referências de design: Intelligence Layer (palco #050505, pílulas de alto contraste),
   Securify (navegação em pílulas de vidro, números grandes) e Halo (cartões de canto largo).
   As regras de cor abaixo foram geradas por  tools/gerar-tema-noite.py  (não edite à mão;
   rode o script de novo se surgirem classes de cor novas). O resto do arquivo é manual.
   =========================================================================== */

{P} {{
  color-scheme: dark;
  --n-bg: #070B08;
  --n-surface: #101712;
  --n-raised: #151E17;
  --n-line: rgba(255,255,255,.09);
  --n-ink: #04170A;
  --n-accent: #00D700;
  /* variáveis do Stone usadas por regras do tema: dá a elas valores escuros/claros coerentes */
  --color-slate-50:#0C120E; --color-slate-100:#141C16; --color-slate-200:#1B261D; --color-slate-300:#263229;
  --color-slate-400:#7E9285; --color-slate-500:#92A497; --color-slate-600:#8FA195; --color-slate-700:#CFDBD2;
  --color-slate-800:#E6EEE8; --color-slate-900:#F2F7F3; --color-slate-950:#F4F8F5;
  --color-emerald-400:#00D700; --color-emerald-500:#00D700; --color-emerald-600:#00D700;
  --color-emerald-700:#2BE646; --color-emerald-800:#0B4020; --color-emerald-900:#072B15; --color-emerald-950:#03170B;
}}
{P} html, html{{ background:#070B08; }}
{P} ::selection {{ background: rgba(0,215,0,.35); color:#fff; }}
{P} body {{ background: var(--n-bg); }}

/* ---------- Superfícies ---------- */
{P} .min-h-screen.bg-slate-50 {{ background-color: var(--n-bg); }}
{P} .bg-white {{ background-color: var(--n-surface); }}
{P} .bg-white\\/90, {P} .bg-white\\/95 {{ background-color: rgba(16,23,18,.9); }}

/* ---------- Fundos vivos (verde, âmbar, pílulas claras): texto e ícones em tinta escura ---------- */
{BRILHO_SEL} {{ color: var(--n-ink); }}
{BRILHO_TXT} {{ color: var(--n-ink); }}
{BRILHO_DESC} {{ color: var(--n-ink); }}
{BRILHO_CHIP} {{ background-color: rgba(4,23,10,.14); }}
/* Botões e links com fundo slate escuro viram pílula clara (como nas referências); painéis continuam escuros */
{P} button.bg-slate-700, {P} button.bg-slate-800, {P} button.bg-slate-900, {P} button.bg-slate-950,
{P} a.bg-slate-700, {P} a.bg-slate-800, {P} a.bg-slate-900, {P} a.bg-slate-950 {{ background-color: #E9F2EB; color: var(--n-ink); }}
{P} button.bg-slate-700 svg, {P} button.bg-slate-800 svg, {P} button.bg-slate-900 svg, {P} button.bg-slate-950 svg,
{P} a.bg-slate-800 svg, {P} a.bg-slate-900 svg {{ color: inherit; }}
{P} button.hover\\:bg-slate-700:hover, {P} button.hover\\:bg-slate-800:hover, {P} button.hover\\:bg-slate-900:hover,
{P} a.hover\\:bg-slate-800:hover {{ background-color: #FFFFFF; }}
{P} .bg-slate-800, {P} .bg-slate-900, {P} .bg-slate-950 {{ border-color: var(--n-line); }}
{P} .bg-emerald-800.text-white, {P} .bg-emerald-900.text-white {{ color: #fff; }}
{P} .bg-red-500.text-white, {P} .bg-red-600.text-white {{ color:#fff; }}
{P} .bg-white\\/10, {P} .bg-white\\/15, {P} .bg-white\\/20 {{ background-color: rgba(255,255,255,.1); }}

/* ---------- Tipografia: números e títulos mais leves e apertados ---------- */
{P} .font-black, {P} .font-extrabold {{ font-weight: 700; }}
{P} h1, {P} h2 {{ letter-spacing: -0.03em; }}
{P} .tabular-nums {{ font-feature-settings: "tnum" 1; }}

/* ---------- Cabeçalho: pílula de vidro escuro ---------- */
{P} [data-st="header"] {{ background: linear-gradient(to bottom, var(--n-bg) 70%, transparent); }}
{P} [data-st="header-inner"] {{
  background: rgba(16,23,18,.78);
  border: 1px solid var(--n-line);
  box-shadow: 0 10px 30px rgba(0,0,0,.35);
  -webkit-backdrop-filter: blur(16px) saturate(140%);
  backdrop-filter: blur(16px) saturate(140%);
}}
{P} [data-st="header-inner"] button[class*="bg-emerald-600"] {{ background-color: var(--n-accent); color: var(--n-ink); }}

/* ---------- Menu lateral da Performance (telas largas) ---------- */
@media (min-width: 1024px) {{
  {P} [data-st="perf-nav"] {{ background: rgba(16,23,18,.78); border: 1px solid var(--n-line); box-shadow: 0 10px 30px rgba(0,0,0,.35); -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); }}
  {P} [data-st="perf-nav"] button svg {{ color: #8FA195; }}
  {P} [data-st="perf-nav"] button:hover {{ background: rgba(255,255,255,.07); }}
  {P} [data-st="perf-nav"] button[data-active="true"], {P} [data-st="perf-nav"] button[data-active="true"]:hover {{ background: var(--n-accent); }}
  {P} [data-st="perf-nav"] button[data-active="true"] svg {{ color: var(--n-ink); }}
}}
{P} [data-st="perf-nav"] {{ background-color: var(--n-surface); }}

/* ---------- Cartões e destaque ---------- */
{P} [data-st="card"] {{ border: 1px solid var(--n-line); box-shadow: inset 0 1px 0 rgba(255,255,255,.04); }}
{P} [data-st="card"]:not(.border-emerald-200) {{ border-color: var(--n-line); }}
{P} [data-st="card"]:hover {{ box-shadow: inset 0 1px 0 rgba(255,255,255,.06), 0 0 0 1px rgba(0,215,0,.25); }}
{P} [data-st="hero"] {{ background: #0A3A1C; border: 1px solid rgba(255,255,255,.08); box-shadow: none; }}
{P} [data-st="hero"] button.bg-emerald-500 {{ background-color: var(--n-accent); color: var(--n-ink); }}
{P} [data-st="hero"] button.bg-emerald-500:hover {{ background-color: #2BE646; }}

/* Cartões e blocos comuns: borda fina no lugar de sombra (sombra não aparece no escuro) */
{P} .shadow-sm {{ box-shadow: inset 0 1px 0 rgba(255,255,255,.035); }}
{P} .shadow-md, {P} .shadow-lg {{ box-shadow: 0 8px 28px rgba(0,0,0,.45); }}

/* ---------- Campos ---------- */
{P} input, {P} select, {P} textarea {{ color-scheme: dark; }}
{P} input::placeholder, {P} textarea::placeholder {{ color: #6B7F70; }}
{P} select option {{ background: #151E17; color: #F2F7F3; }}

/* Etiquetas coloridas por cor de gráfico (fundo definido na hora): no Noite as cores são vivas, o texto fica escuro */
{P} [class*="text-white"][style*="background"] {{ color: var(--n-ink); }}

/* ---------- Degradês que terminam em branco fixo ---------- */
{P} .from-white {{ --tw-gradient-from: var(--n-surface); }}
{P} .via-white  {{ --tw-gradient-via:  var(--n-surface); }}
{P} .to-white   {{ --tw-gradient-to:   var(--n-surface); }}

/* ---------- Gráficos feitos à mão em SVG: cores fixas de cinza viram tons escuros ---------- */
{P} svg [stroke="#e2e8f0"], {P} svg [stroke="#f1f5f9"], {P} svg [stroke="#cbd5e1"] {{ stroke: rgba(255,255,255,.09); }}
{P} svg [fill="#94a3b8"], {P} svg [fill="#64748b"], {P} svg [fill="#475569"] {{ fill: #8FA195; }}
{P} svg [fill="#f1f5f9"], {P} svg [fill="#e2e8f0"] {{ fill: #1B261D; }}

/* ---------- Gráficos (recharts) ---------- */
{P} .recharts-cartesian-grid line {{ stroke: rgba(255,255,255,.08); }}
{P} .recharts-text, {P} .recharts-cartesian-axis-tick-value {{ fill: #8FA195; }}
{P} .recharts-legend-item-text {{ color: #B0BFB4 !important; }}
{P} .recharts-tooltip-wrapper .recharts-default-tooltip {{ background: #151E17 !important; border: 1px solid var(--n-line) !important; }}
{P} .recharts-default-tooltip .recharts-tooltip-label, {P} .recharts-default-tooltip .recharts-tooltip-item {{ color: #E6EEE8 !important; }}

/* ---------- Grão (só em telas maiores: poupa o celular dos agentes) ---------- */
@media (min-width: 768px) {{
  {P} body::before {{
    content: ""; position: fixed; inset: 0; z-index: 70; pointer-events: none; opacity: .05; mix-blend-mode: overlay;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  }}
}}
@media (prefers-reduced-transparency: reduce) {{
  {P} [data-st="header-inner"], {P} [data-st="perf-nav"] {{ background: var(--n-surface); -webkit-backdrop-filter: none; backdrop-filter: none; }}
  {P} body::before {{ display: none; }}
}}

/* ===========================================================================
   REGRAS DE COR GERADAS ({len(regras)}): texto, fundo, borda, anel e degradê de cada classe usada no app
   =========================================================================== */
''' + '\n'.join(regras) + '\n'

(RAIZ/'src/design-system/theme-noite.css').write_text(CSS, encoding='utf-8')
print(f'ok: {len(regras)} regras geradas ->', 'src/design-system/theme-noite.css')
