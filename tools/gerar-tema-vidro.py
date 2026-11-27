#!/usr/bin/env python3
"""
Gera src/design-system/theme-vidro.css: tema claro "Vidro" do Hermes (fundo em degradê, cartões de vidro,
pílulas pretas para ação principal, cartões em carvão para destaque, verde Stone como acento).
Vale com  <html data-theme="stone" data-mode="vidro">.  Só as regras de cor por classe são geradas
(slate e emerald); o restante é manual. Rode de novo se surgirem classes de cor novas:
    python3 tools/gerar-tema-vidro.py
"""
import re, glob, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
P = ':root[data-theme="stone"][data-mode="vidro"]'

BG = {
 'slate':   {50:'rgba(255,255,255,.5)',100:'rgba(22,26,24,.045)',200:'rgba(22,26,24,.08)',300:'rgba(22,26,24,.13)',400:'#A9B1AD',500:'#858E8A',600:'#4A524E',700:'#333A37',800:'#2B302D',900:'#1E2220',950:'#121514'},
 'emerald': {50:'rgba(0,168,0,.07)',100:'rgba(0,168,0,.13)',200:'rgba(0,168,0,.2)',300:'rgba(0,168,0,.32)',400:'#00B300',500:'#00A800',600:'#161A18',700:'#000000',800:'#2B302D',900:'#1F2321',950:'#131614'},
}
TX = {
 'slate':   {50:'#FFFFFF',100:'#F2F4F3',200:'#DDE2DF',300:'#6B7470',400:'#566059',500:'#4A524E',600:'#3E4542',700:'#2D3330',800:'#202523',900:'#161A18',950:'#0E1110'},
 'amber':   {400:'#8A5200',500:'#A35F00',600:'#965600',700:'#7A4700',800:'#653A00',900:'#4D2C00'},
 'red':     {400:'#C23030',500:'#CC2E2E',600:'#BF2B2B',700:'#A82020',800:'#8C1A1A',900:'#701414'},
 'emerald': {50:'#F1FFF1',100:'#E2F7E5',200:'#C5ECCB',300:'#8EDB9B',400:'#3DBE5C',500:'#0B7D29',600:'#0A6E25',700:'#0A6122',800:'#0A531E',900:'#08431A',950:'#063514'},
}
BD = {
 'slate':   {50:'rgba(22,26,24,.04)',100:'rgba(22,26,24,.06)',200:'rgba(22,26,24,.09)',300:'rgba(22,26,24,.14)',400:'rgba(22,26,24,.22)',500:'rgba(22,26,24,.3)',600:'rgba(22,26,24,.4)',700:'rgba(22,26,24,.5)'},
 'emerald': {100:'rgba(0,168,0,.18)',200:'rgba(0,168,0,.3)',300:'rgba(0,168,0,.45)',400:'#00A800',500:'#00A800',600:'#161A18',700:'#000000'},
}
TABELA = {'bg':BG,'from':BG,'via':BG,'to':BG,'text':TX,'placeholder':TX,'stroke':TX,'fill':TX,'accent':TX,
          'border':BD,'ring':BD,'divide':BD,'outline':BD}
PROP = {'placeholder':'color','bg':'background-color','text':'color','border':'border-color','divide':'border-color','stroke':'stroke','fill':'fill','accent':'accent-color','outline':'outline-color'}
ESTADO = {'hover':':hover','focus':':focus','focus-visible':':focus-visible','active':':active','disabled':':disabled','focus-within':':focus-within'}

def perto(tab, passo): return tab[min(tab, key=lambda k: abs(k-passo))]
def alpha(cor, a):
    if a is None: return cor
    al = int(a)/100
    if cor.startswith('#'):
        return f'rgba({int(cor[1:3],16)},{int(cor[3:5],16)},{int(cor[5:7],16)},{al:g})'
    m = re.match(r'rgba\((\d+),(\d+),(\d+),([\d.]+)\)', cor)
    return f'rgba({m.group(1)},{m.group(2)},{m.group(3)},{float(m.group(4))*al:.3g})' if m else cor
def esc(c): return re.sub(r'([:/.\[\]%#])', r'\\\1', c)

toks = set()
for f in glob.glob(str(RAIZ/'src/**/*.tsx'), recursive=True):
    for m in re.finditer(r'(?<![\w-])((?:[a-z-]+:)*)(text|bg|border|ring|divide|from|to|via|fill|stroke|placeholder|accent|outline)-(slate|emerald|amber|red)-(\d{2,3})(?:/(\d+))?', open(f,encoding='utf-8').read()):
        toks.add(m.groups())

regras = []
for var, prop, pal, passo, a in sorted(toks, key=lambda t:(t[1],t[2],int(t[3]),t[0],t[4] or '')):
    vs = [v for v in var.rstrip(':').split(':') if v]
    if any(v not in ESTADO and v != 'placeholder' for v in vs): continue
    tab = TABELA[prop].get(pal)
    if not tab: continue
    cor = alpha(perto(tab, int(passo)), a)
    cls = f'{var}{prop}-{pal}-{passo}' + (f'/{a}' if a else '')
    sel = '.' + esc(cls)
    for v in vs:
        sel += ESTADO.get(v, '::placeholder' if v == 'placeholder' else '')
    if prop == 'placeholder': sel += '::placeholder'
    if prop in ('from','via','to'): corpo = f'--tw-gradient-{prop}:{cor}'
    elif prop == 'ring': corpo = f'--tw-ring-color:{cor}'
    elif prop == 'divide': sel = '.' + esc(cls) + ' > :not(:last-child)'; corpo = f'border-color:{cor}'
    else: corpo = f'{PROP[prop]}:{cor}'
    regras.append(f'{P} {sel}{{{corpo}}}')

ESCUROS = ['.bg-slate-800','.bg-slate-900','.bg-slate-950','.bg-emerald-800','.bg-emerald-900','[class*="from-slate-9"]','[class*="from-slate-8"]','[class*="from-emerald-9"]','[data-st="hero"]']
def _desc(n): return ', '.join(f'{P} {e} .text-slate-{n}' for e in ESCUROS)
ESCURO_200, ESCURO_300, ESCURO_400, ESCURO_500 = _desc(200), _desc(300), _desc(400), _desc(500)

CSS = f'''/* ===========================================================================
   TEMA VIDRO (claro): vale com  <html data-theme="stone" data-mode="vidro">.
   Camada por cima do Stone: fundo em degradê suave, cartões de vidro translúcido, navegação central
   em pílula (visão ativa em preto), botões de ação em círculos, cartões em carvão só para destaque.
   Acento: verde Stone (a marca do Hermes). Regras de cor geradas por tools/gerar-tema-vidro.py.
   =========================================================================== */

{P} {{
  color-scheme: light;
  --v-ink: #161A18;
  --v-charcoal: #2B302D;
  --v-glass: rgba(255,255,255,.64);
  --v-glass-line: rgba(255,255,255,.82);
  --v-shadow: 0 10px 34px rgba(34,46,40,.08);
  --color-slate-50:#F3F5F3; --color-slate-100:#E7EBE8; --color-slate-200:#D5DBD7; --color-slate-300:#B4BBB7;
  --color-slate-400:#566059; --color-slate-500:#4A524E; --color-slate-600:#3E4542; --color-slate-700:#2D3330;
  --color-slate-800:#232826; --color-slate-900:#161A18; --color-slate-950:#0E1110;
  --color-emerald-400:#00B300; --color-emerald-500:#00A800; --color-emerald-600:#161A18;
  --color-emerald-700:#000; --color-emerald-800:#2B302D; --color-emerald-900:#1F2321; --color-emerald-950:#131614;
}}
{P} html, html {{ background:#D8DED7; }}
{P} ::selection {{ background: rgba(0,168,0,.28); }}

/* ---------- Fundo: degradê suave de ponta a ponta (fixo, sem repintar ao rolar) ---------- */
{P} body {{ background: transparent; }}
{P} body::before {{
  content:""; position:fixed; inset:0; z-index:-1; pointer-events:none;
  background: linear-gradient(135deg, #C3CFC9 0%, #D7DED5 40%, #E9E3D7 78%, #EFE2D4 100%);
}}
{P} .min-h-screen.bg-slate-50, {P} .min-h-screen.bg-slate-100 {{ background-color: transparent; }}

/* ---------- Superfícies de vidro ---------- */
{P} .bg-white {{ background-color: var(--v-glass); }}
{P} .bg-white\\\\/90, {P} .bg-white\\\\/95 {{ background-color: rgba(255,255,255,.78); }}
{P} .bg-white[class*="border-slate-"] {{ border-color: var(--v-glass-line); }}
{P} .shadow-sm {{ box-shadow: var(--v-shadow); }}
{P} .shadow-md, {P} .shadow-lg, {P} .shadow-xl {{ box-shadow: 0 18px 44px rgba(34,46,40,.14); }}
@media (min-width: 768px) {{
  {P} .bg-white.rounded-2xl, {P} .bg-white.rounded-3xl, {P} [data-st="card"] {{
    -webkit-backdrop-filter: blur(22px) saturate(150%); backdrop-filter: blur(22px) saturate(150%);
  }}
}}
{P} [role="dialog"].bg-white {{ background-color: rgba(255,255,255,.93); }}

/* ---------- Tipografia: títulos em peso médio, mais apertados ---------- */
{P} h1, {P} h2 {{ font-family: "Roobert", system-ui, sans-serif; font-weight: 500; letter-spacing: -0.035em; }}
{P} .font-black, {P} .font-extrabold {{ font-weight: 600; }}

/* ---------- Cabeçalho: marca à esquerda, visões no centro, ações em círculos à direita ---------- */
{P} [data-st="header"] {{ background: transparent; border: 0; }}
{P} [data-st="header-inner"] {{
  background: var(--v-glass); border: 1px solid var(--v-glass-line); box-shadow: var(--v-shadow);
  -webkit-backdrop-filter: blur(22px) saturate(150%); backdrop-filter: blur(22px) saturate(150%);
}}
{P} [data-st="header-inner"] button[class*="bg-emerald-600"] {{ background-color: var(--v-ink); color: #fff; }}
{P} [data-st="header-views"] {{ background: rgba(255,255,255,.7); border-color: rgba(255,255,255,.9); }}
@media (min-width: 1280px) {{
  {P} [data-st="header-views"] {{ position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); }}
  {P} [data-st="header-user-text"], {P} [data-st="header-label"] {{ display:none; }}
  {P} [data-st="header-iconbtn"] {{ width:44px; height:44px; padding:0; justify-content:center; background: rgba(255,255,255,.7); border-color: rgba(255,255,255,.9); }}
  {P} [data-st="header-user"] {{ border-left: 0; padding-left: 0; }}
}}

/* ---------- Menu lateral da Performance (telas largas) ---------- */
@media (min-width: 1024px) {{
  {P} [data-st="perf-nav"] {{ background: var(--v-glass); border: 1px solid var(--v-glass-line); box-shadow: var(--v-shadow); -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px); }}
  {P} [data-st="perf-nav"] button svg {{ color: #4A524E; }}
  {P} [data-st="perf-nav"] button:hover {{ background: rgba(22,26,24,.06); }}
  {P} [data-st="perf-nav"] button[data-active="true"], {P} [data-st="perf-nav"] button[data-active="true"]:hover {{ background: var(--v-ink); }}
  {P} [data-st="perf-nav"] button[data-active="true"] svg {{ color: #fff; }}
}}
{P} [data-st="perf-nav"] {{ background-color: var(--v-glass); }}

/* ---------- Cartões, destaque em carvão ---------- */
{P} [data-st="card"] {{ background-color: var(--v-glass); border: 1px solid var(--v-glass-line); box-shadow: var(--v-shadow); }}
{P} [data-st="card"]:not(.border-emerald-200) {{ border-color: var(--v-glass-line); }}
{P} [data-st="hero"] {{ background: var(--v-charcoal); border: 0; box-shadow: 0 18px 44px rgba(34,46,40,.22); }}
{P} [data-st="hero"] button.bg-emerald-500 {{ background-color: #00B300; color: #0E1110; }}
{P} .bg-emerald-800, {P} .bg-emerald-900 {{ background-color: var(--v-charcoal); }}
{P} .bg-emerald-800 {{ box-shadow: 0 18px 44px rgba(34,46,40,.2); }}
{P} .bg-emerald-500.text-white, {P} .bg-emerald-400.text-white {{ color: #0E1110; }}
/* Medalhas douradas: número escuro */
{P} .bg-amber-300.text-white, {P} .bg-amber-400.text-white, {P} .bg-amber-500.text-white {{ color: #3B2600; }}
/* Etiquetas coloridas pelas cores do gráfico (fundo definido na hora): texto escuro */
{P} [class*="text-white"][style*="background"] {{ color: #0E1110; }}
/* Dentro de botões e abas pretos: selos e textos verdes ficam claros */
{P} .bg-emerald-600 [class*="bg-emerald-50"], {P} .bg-emerald-600 [class*="bg-emerald-100"], {P} .bg-emerald-600 [class*="bg-emerald-200"] {{ background-color: rgba(255,255,255,.18); }}
{P} .bg-emerald-600 [class*="text-emerald-"] {{ color: #C5ECCB; }}
{P} .bg-emerald-600 svg {{ color: inherit; }}

/* ---------- Painéis escuros (carvão): textos de apoio ficam claros ---------- */
{ESCURO_200} {{ color: #DDE2DF; }}
{ESCURO_300} {{ color: #C3CCC6; }}
{ESCURO_400} {{ color: #A9B4AD; }}
{ESCURO_500} {{ color: #97A39C; }}

/* ---------- Campos ---------- */
{P} input, {P} select, {P} textarea {{ color-scheme: light; }}

@media (prefers-reduced-transparency: reduce) {{
  {P} .bg-white, {P} [data-st="card"], {P} [data-st="header-inner"], {P} [data-st="perf-nav"] {{ background-color: #fff; -webkit-backdrop-filter:none; backdrop-filter:none; }}
}}

/* ===========================================================================
   REGRAS DE COR GERADAS ({len(regras)}): slate e emerald, texto/fundo/borda/anel/degradê
   =========================================================================== */
''' + '\n'.join(regras) + '\n'
(RAIZ/'src/design-system/theme-vidro.css').write_text(CSS, encoding='utf-8')
print(f'ok: {len(regras)} regras ->', 'src/design-system/theme-vidro.css')
