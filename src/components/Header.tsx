import React, { useEffect, useRef, useState } from 'react';
import { UserAgent } from '../types';
import {
  ShieldCheck, Code2, LayoutDashboard, Smartphone, Building2, Crown, LogOut, BarChart3, Palette, Menu, X, Check,
} from 'lucide-react';
import { DeliveryLogo } from './DeliveryLogo';

type ViewMode = 'AGENTE' | 'LIDER' | 'ADMIN' | 'PERFORMANCE';

interface HeaderProps {
  currentUser: UserAgent;
  viewMode: ViewMode;
  onToggleViewMode: (mode: ViewMode) => void;
  onOpenJsonInspector: () => void;
  onOpenMachineList: () => void;
  onLogout?: () => void;
}

const TEMAS = ['classico', 'stone', 'glass', 'noite', 'vidro'] as const;
type Tema = (typeof TEMAS)[number];
const NOMES_TEMA: Record<Tema, string> = { classico: 'Clássico', stone: 'Stone', glass: 'Stone Glass', noite: 'Noite', vidro: 'Vidro' };

const temaAtual = (): Tema => {
  const el = document.documentElement;
  if (el.getAttribute('data-theme') !== 'stone') return 'classico';
  if (el.getAttribute('data-mode') === 'noite') return 'noite';
  if (el.getAttribute('data-mode') === 'vidro') return 'vidro';
  return el.getAttribute('data-glass') === 'on' ? 'glass' : 'stone';
};

const VIEWS: { mode: ViewMode; short: string; label: string; title: string; Icon: React.ElementType; highlight?: boolean }[] = [
  { mode: 'AGENTE', short: 'Agente', label: 'Agente em campo', title: 'Modo Agente em Campo', Icon: Smartphone },
  { mode: 'LIDER', short: 'Líder', label: 'Líder de franquia', title: 'Modo Líder de Franquia', Icon: LayoutDashboard },
  { mode: 'ADMIN', short: 'Admin', label: 'Administrador', title: 'Acesso de Administrador', Icon: Crown },
  { mode: 'PERFORMANCE', short: 'Performance Operacional', label: 'Performance operacional', title: 'HERMES Performance Operacional', Icon: BarChart3, highlight: true },
];

const cargo = (u: UserAgent) =>
  u.jobTitle ||
  (u.role === 'ADMIN' ? 'Administrador Geral' : u.role === 'AGENTE_CAMPO' ? 'Agente de Campo' : u.role === 'TECNICO' ? 'Técnico de Campo' : 'Líder Regional');

export const Header: React.FC<HeaderProps> = ({
  currentUser,
  viewMode,
  onToggleViewMode,
  onOpenJsonInspector,
  onOpenMachineList,
  onLogout,
}) => {
  const proximoTema = TEMAS[(TEMAS.indexOf(temaAtual()) + 1) % TEMAS.length];
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  // Passa para o próximo tema (Clássico > Stone > Stone Glass). A escolha fica salva no navegador;
  // a página recarrega para que fontes, cores e gráficos troquem juntos.
  const alternarTema = () => {
    try {
      localStorage.setItem('hermes-tema', proximoTema);
    } catch {
      /* sem acesso ao armazenamento: não faz nada */
    }
    window.location.reload();
  };

  // Menu compacto: fecha com Esc e ao tocar fora.
  useEffect(() => {
    if (!menuOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setMenuOpen(false);
    const onDown = (e: MouseEvent | TouchEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) setMenuOpen(false);
    };
    document.addEventListener('keydown', onKey);
    document.addEventListener('mousedown', onDown);
    document.addEventListener('touchstart', onDown);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('mousedown', onDown);
      document.removeEventListener('touchstart', onDown);
    };
  }, [menuOpen]);

  const act = (fn: () => void) => () => {
    setMenuOpen(false);
    fn();
  };

  const menuItem =
    'flex w-full min-h-[44px] items-center gap-3 rounded-[14px] px-3 text-left text-sm font-medium text-slate-700 transition-colors hover:bg-slate-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500';

  const avatar = (
    <div className="relative flex-shrink-0">
      <img
        src={currentUser.avatarUrl}
        alt={currentUser.name}
        title={currentUser.name}
        className="h-9 w-9 rounded-full object-cover ring-2 ring-emerald-500/40 sm:h-10 sm:w-10"
      />
      <span
        className={`absolute -bottom-0.5 -right-0.5 h-3 w-3 rounded-full border-2 border-white ${
          currentUser.status === 'EM_JORNADA' ? 'bg-emerald-500' : currentUser.status === 'PAUSADO' ? 'bg-amber-400' : 'bg-red-500'
        }`}
        title={`Status: ${currentUser.status}`}
      />
    </div>
  );

  return (
    <header data-st="header" className="sticky top-0 z-40 w-full border-b border-slate-200 bg-white/90 px-4 py-3 shadow-sm backdrop-blur-xl">
      <div data-st="header-inner" className="mx-auto flex max-w-7xl items-center justify-between gap-3">
        {/* Marca e franquia */}
        <div className="flex min-w-0 items-center gap-3">
          <DeliveryLogo size="md" />
          <div className="min-w-0">
            <span className="flex items-center gap-1.5 text-base font-black tracking-tight text-slate-900 sm:text-lg">
              HERMES
              <span className="hidden rounded-full border border-emerald-200 bg-emerald-100 px-2 py-0.5 text-[10px] font-bold uppercase text-emerald-800 sm:inline-block">
                SISTEMA LOGÍSTICO
              </span>
            </span>
            <p className="flex items-center gap-1 text-xs text-slate-500">
              <Building2 className="h-3 w-3 flex-shrink-0 text-emerald-600" aria-hidden="true" />
              <span className="max-w-[9.5rem] truncate sm:max-w-[16rem]">{currentUser.franchiseName}</span>
            </p>
          </div>
        </div>

        {/* ===== Telas largas (xl+): barra completa ===== */}
        <div className="hidden items-center gap-3 xl:flex">
          <div data-st="header-views" className="flex rounded-xl border border-slate-200 bg-slate-100 p-1 text-xs">
            {VIEWS.map(({ mode, short, title, Icon, highlight }) => (
              <button
                key={mode}
                onClick={() => onToggleViewMode(mode)}
                aria-pressed={viewMode === mode}
                title={title}
                className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 font-semibold transition-all ${
                  viewMode === mode
                    ? 'bg-emerald-600 text-white shadow-sm'
                    : highlight
                    ? 'border border-emerald-200 bg-emerald-50/80 font-bold text-slate-700 hover:text-slate-950'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <Icon className={`h-3.5 w-3.5 ${highlight && viewMode !== mode ? 'text-emerald-700' : ''}`} />
                <span>{short}</span>
              </button>
            ))}
          </div>

          <button
            onClick={onOpenMachineList}
            data-st="header-iconbtn"
            title="Maquininhas"
            aria-label="Maquininhas"
            className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-800 transition-all hover:bg-slate-200"
          >
            <ShieldCheck className="h-3.5 w-3.5 text-emerald-600" />
            <span data-st="header-label">Maquininhas</span>
          </button>

          <button
            onClick={onOpenJsonInspector}
            data-st="header-iconbtn"
            className="rounded-xl border border-slate-200 bg-slate-100 p-2 text-slate-500 transition-all hover:bg-slate-200 hover:text-emerald-600"
            title="Inspecionar Estrutura de Dados JSON"
            aria-label="Inspecionar estrutura de dados JSON"
          >
            <Code2 className="h-4 w-4" />
          </button>

          <button
            onClick={alternarTema}
            data-st="header-iconbtn"
            className="rounded-xl border border-slate-200 bg-slate-100 p-2 text-slate-500 transition-all hover:bg-slate-200 hover:text-emerald-600"
            title={`Tema atual: ${NOMES_TEMA[temaAtual()]}. Clique para mudar para ${NOMES_TEMA[proximoTema]}.`}
            aria-label={`Alternar tema visual (agora: ${NOMES_TEMA[temaAtual()]})`}
          >
            <Palette className="h-4 w-4" />
          </button>

          <div data-st="header-user" className="flex items-center gap-2.5 border-l border-slate-200 pl-3">
            {avatar}
            <div data-st="header-user-text" className="flex flex-col justify-center text-left">
              <p className="max-w-[180px] truncate text-sm font-black leading-tight text-slate-900">{currentUser.name}</p>
              <p className="mt-0.5 max-w-[180px] truncate text-[10px] font-extrabold uppercase leading-none tracking-wider text-emerald-700">
                {cargo(currentUser)}
              </p>
            </div>
            {onLogout && (
              <button
                onClick={onLogout}
                data-st="header-iconbtn"
                className="ml-1 flex-shrink-0 rounded-xl border border-slate-200 bg-slate-100 p-2 text-slate-400 transition-all hover:border-red-200 hover:bg-red-50 hover:text-red-600"
                title="Sair da conta"
                aria-label="Sair da conta"
              >
                <LogOut className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>

        {/* ===== Celular e telas médias: avatar + menu ===== */}
        <div ref={menuRef} className="relative flex items-center gap-2 xl:hidden">
          <div className="hidden text-right md:block">
            <p className="max-w-[180px] truncate text-sm font-black leading-tight text-slate-900">{currentUser.name}</p>
            <p className="mt-0.5 max-w-[180px] truncate text-[10px] font-extrabold uppercase leading-none tracking-wider text-emerald-700">
              {cargo(currentUser)}
            </p>
          </div>
          {avatar}
          <button
            onClick={() => setMenuOpen((v) => !v)}
            aria-expanded={menuOpen}
            aria-controls="hm-menu"
            aria-label={menuOpen ? 'Fechar menu' : 'Abrir menu'}
            className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-full border border-slate-200 bg-slate-100 text-slate-700 transition-colors hover:bg-slate-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500"
          >
            {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>

          {menuOpen && (
            <div
              id="hm-menu"
              className="absolute right-0 top-full z-50 mt-3 w-[min(22rem,calc(100vw-2rem))] rounded-[1.5rem] border border-slate-200 bg-white p-2 shadow-[0_16px_40px_rgba(30,40,30,0.16)]"
            >
              <div className="px-3 pb-2 pt-2 md:hidden">
                <p className="truncate text-sm font-black text-slate-900">{currentUser.name}</p>
                <p className="truncate text-[10px] font-extrabold uppercase tracking-wider text-emerald-700">{cargo(currentUser)}</p>
              </div>

              <p className="px-3 pb-1 pt-2 text-[11px] font-medium uppercase tracking-[0.14em] text-slate-500">Visão</p>
              {VIEWS.map(({ mode, label, Icon }) => (
                <button
                  key={mode}
                  onClick={act(() => onToggleViewMode(mode))}
                  aria-pressed={viewMode === mode}
                  className={`${menuItem} ${viewMode === mode ? 'bg-emerald-50 text-emerald-800' : ''}`}
                >
                  <Icon className="h-4 w-4 flex-shrink-0 text-emerald-700" />
                  <span className="flex-1">{label}</span>
                  {viewMode === mode && <Check className="h-4 w-4 text-emerald-700" aria-hidden="true" />}
                </button>
              ))}

              <div className="my-2 h-px bg-slate-200" />

              <button onClick={act(onOpenMachineList)} className={menuItem}>
                <ShieldCheck className="h-4 w-4 flex-shrink-0 text-emerald-700" />
                Maquininhas
              </button>
              <button onClick={act(onOpenJsonInspector)} className={menuItem}>
                <Code2 className="h-4 w-4 flex-shrink-0 text-slate-500" />
                Inspecionar dados (JSON)
              </button>
              <button onClick={alternarTema} className={menuItem}>
                <Palette className="h-4 w-4 flex-shrink-0 text-slate-500" />
                Tema: {NOMES_TEMA[temaAtual()]}
              </button>

              {onLogout && (
                <>
                  <div className="my-2 h-px bg-slate-200" />
                  <button onClick={act(onLogout)} className={`${menuItem} text-red-700 hover:bg-red-50`}>
                    <LogOut className="h-4 w-4 flex-shrink-0" />
                    Sair da conta
                  </button>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
