import React, { useEffect, useState } from 'react';
import { Machine, UserAgent, SLATicket, FuelLog, Vehicle } from '../types';
import { Award, ShieldCheck, Clock, Fuel, Users, Navigation, CheckCircle2 } from 'lucide-react';
import { motion, useReducedMotion } from 'motion/react';

interface LeaderDashboardProps {
  currentUser?: UserAgent;
  machines: Machine[];
  agents: UserAgent[];
  slaTickets: SLATicket[];
  fuelLogs: FuelLog[];
  vehicles: Vehicle[];
  onOpenMachineList: () => void;
}

const EASE = [0.22, 1, 0.36, 1] as const;
const nf1 = new Intl.NumberFormat('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });

const TIPO_CHAMADO: Record<SLATicket['type'], string> = {
  INSTALACAO: 'Instalação',
  TROCA_DE_MAQUINA: 'Troca de máquina',
  MANUTENCAO_URGENTE: 'Manutenção urgente',
  TREINAMENTO: 'Treinamento',
};
const PRIORIDADE: Record<SLATicket['priority'], { label: string; cls: string; peso: number }> = {
  ALTA: { label: 'Alta', cls: 'border-red-200 bg-red-50 text-red-700', peso: 0 },
  MEDIA: { label: 'Média', cls: 'border-amber-200 bg-amber-50 text-amber-700', peso: 1 },
  BAIXA: { label: 'Baixa', cls: 'border-slate-200 bg-slate-100 text-slate-600', peso: 2 },
};

type Grupo = 'campo' | 'pausa' | 'fora';
const grupoDoStatus = (s: UserAgent['status']): Grupo =>
  s === 'EM_JORNADA' ? 'campo' : s === 'PAUSADO' || s === 'EM_PAUSA' ? 'pausa' : 'fora';
const STATUS_AGENTE: Record<Grupo, { label: string; cls: string; dot: string }> = {
  campo: { label: 'Em campo', cls: 'border-emerald-300 bg-emerald-50 text-emerald-700', dot: 'bg-emerald-500' },
  pausa: { label: 'Em pausa', cls: 'border-amber-300 bg-amber-50 text-amber-700', dot: 'bg-amber-500' },
  fora: { label: 'Fora de serviço', cls: 'border-slate-300 bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
};

const pct = (done: number, target: number) => (target > 0 ? Math.min(100, Math.round((done / target) * 100)) : 0);

const KpiCard: React.FC<{ label: string; icon: React.ElementType; value: React.ReactNode; note: string }> = ({
  label, icon: Icon, value, note,
}) => (
  <div className="flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
    <div className="flex items-center justify-between gap-2">
      <span className="text-[10px] font-medium uppercase tracking-[0.12em] text-slate-500 sm:text-[11px] sm:tracking-[0.14em]">{label}</span>
      <span className="hidden h-9 w-9 items-center justify-center rounded-xl sm:flex bg-emerald-50 text-emerald-700">
        <Icon className="h-4 w-4" aria-hidden="true" />
      </span>
    </div>
    <div className="text-3xl font-black leading-none tabular-nums tracking-tight text-slate-900 sm:text-4xl">{value}</div>
    <p className="border-t border-slate-100 pt-3 text-xs leading-relaxed text-slate-500">{note}</p>
  </div>
);

export const LeaderDashboard: React.FC<LeaderDashboardProps> = ({
  currentUser,
  machines,
  agents,
  slaTickets,
  fuelLogs,
  vehicles,
  onOpenMachineList,
}) => {
  const reduce = !!useReducedMotion();
  // As barras "enchem" na primeira exibição.
  const [ready, setReady] = useState(reduce);
  useEffect(() => {
    const id = requestAnimationFrame(() => setReady(true));
    return () => cancelAnimationFrame(id);
  }, []);

  // ---- Máquinas ----
  const totalMachines = machines.length;
  const custodia = [
    { key: 'ESTOQUE', label: 'Estoque', n: machines.filter((m) => m.status === 'ESTOQUE').length, bar: 'bg-slate-400', dot: 'bg-slate-400' },
    { key: 'COM_AGENTE', label: 'Com agente', n: machines.filter((m) => m.status === 'COM_AGENTE').length, bar: 'bg-emerald-500', dot: 'bg-emerald-500' },
    { key: 'PRODUCAO', label: 'Em produção', n: machines.filter((m) => m.status === 'PRODUCAO').length, bar: 'bg-emerald-800', dot: 'bg-emerald-800' },
    { key: 'MANUTENCAO', label: 'Manutenção', n: machines.filter((m) => m.status === 'MANUTENCAO').length, bar: 'bg-amber-500', dot: 'bg-amber-500' },
  ];
  const comAgente = custodia[1].n;

  // ---- Chamados ----
  const totalTickets = slaTickets.length;
  const concluidos = slaTickets.filter((t) => t.status === 'CONCLUIDO').length;
  const abertos = slaTickets
    .filter((t) => t.status === 'A_CAMINHO' || t.status === 'EM_ATENDIMENTO')
    .sort((a, b) => PRIORIDADE[a.priority].peso - PRIORIDADE[b.priority].peso);

  // ---- Frota: média real dos abastecimentos; sem eles, a média cadastrada dos veículos ----
  const kmlLogs = fuelLogs.map((l) => l.calculatedKmL).filter((v) => v > 0);
  const kmlVeic = vehicles.map((v) => v.averageKmL).filter((v) => v > 0);
  const avg = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;
  const kml = kmlLogs.length ? avg(kmlLogs) : kmlVeic.length ? avg(kmlVeic) : null;
  const kmlNote = kmlLogs.length
    ? `Média de ${kmlLogs.length} ${kmlLogs.length === 1 ? 'abastecimento registrado' : 'abastecimentos registrados'}.`
    : kmlVeic.length
    ? `Média cadastrada de ${kmlVeic.length} ${kmlVeic.length === 1 ? 'veículo' : 'veículos'}.`
    : 'Nenhum abastecimento registrado ainda.';

  // ---- Equipe ----
  const nCampo = agents.filter((a) => grupoDoStatus(a.status) === 'campo').length;
  const nPausa = agents.filter((a) => grupoDoStatus(a.status) === 'pausa').length;
  const nFora = agents.length - nCampo - nPausa;
  const equipeNote =
    agents.length === 0
      ? 'Nenhum agente cadastrado.'
      : [`${nPausa} em pausa`, `${nFora} fora de serviço`].join(' · ');

  const ranking = [...agents].sort(
    (a, b) =>
      pct(b.dailyGoal.completed, b.dailyGoal.target) - pct(a.dailyGoal.completed, a.dailyGoal.target) ||
      b.dailyGoal.completed - a.dailyGoal.completed
  );

  const enter = (i: number) => ({
    initial: reduce ? false : { opacity: 0, y: 16 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: 0.6, delay: i * 0.07, ease: EASE },
  });

  return (
    <div className="w-full space-y-6">
      {/* Título */}
      <motion.div {...enter(0)} className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div className="min-w-0">
          <p className="mb-1 text-[11px] font-medium uppercase tracking-[0.16em] text-emerald-700">
            {currentUser?.franchiseName ?? 'Franquia'}
          </p>
          <h2 className="text-3xl tracking-tight text-slate-900 sm:text-4xl">Visão geral da operação</h2>
          <p className="mt-1.5 text-sm text-slate-500">Terminais, chamados, frota e equipe em um só lugar.</p>
        </div>
        <button
          type="button"
          onClick={onOpenMachineList}
          className="flex min-h-[44px] flex-shrink-0 items-center justify-center gap-2 rounded-full bg-emerald-600 px-5 text-sm font-bold text-white shadow-sm transition-all hover:bg-emerald-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500 focus-visible:ring-offset-2 active:scale-[0.97]"
        >
          <ShieldCheck className="h-4 w-4" aria-hidden="true" />
          Ver inventário ({totalMachines})
        </button>
      </motion.div>

      {/* Indicadores */}
      <motion.div {...enter(1)} className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
        <KpiCard
          label="Máquinas"
          icon={ShieldCheck}
          value={totalMachines}
          note={totalMachines === 0 ? 'Nenhuma máquina cadastrada.' : `${comAgente} em campo com os agentes.`}
        />
        <KpiCard
          label="Chamados concluídos"
          icon={Clock}
          value={totalTickets > 0 ? `${Math.round((concluidos / totalTickets) * 100)}%` : '—'}
          note={totalTickets > 0 ? `${concluidos} de ${totalTickets} chamados concluídos.` : 'Nenhum chamado registrado.'}
        />
        <KpiCard
          label="Consumo da frota"
          icon={Fuel}
          value={
            kml === null ? (
              '—'
            ) : (
              <>
                {nf1.format(kml)} <span className="text-sm font-semibold tracking-normal text-slate-500">km/L</span>
              </>
            )
          }
          note={kmlNote}
        />
        <KpiCard
          label="Equipe em campo"
          icon={Users}
          value={
            <>
              {nCampo} <span className="text-sm font-semibold tracking-normal text-slate-500">de {agents.length}</span>
            </>
          }
          note={equipeNote}
        />
      </motion.div>

      {/* Máquinas por situação + chamados em aberto */}
      <motion.div {...enter(2)} className="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:items-start">
        <section aria-labelledby="hm-panorama" className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-7">
          <h3 id="hm-panorama" className="text-[15px] font-extrabold text-slate-900">Onde estão as máquinas</h3>
          <p className="mt-0.5 text-xs text-slate-500">Distribuição por situação de custódia.</p>

          {totalMachines === 0 ? (
            <p className="mt-5 rounded-xl border border-dashed border-slate-300 px-4 py-8 text-center text-sm text-slate-500">
              Nenhuma máquina cadastrada ainda.
            </p>
          ) : (
            <>
              <div
                className="mt-5 flex h-4 w-full gap-0.5 overflow-hidden rounded-full bg-slate-100"
                role="img"
                aria-label={custodia.map((c) => `${c.label}: ${c.n}`).join(', ')}
              >
                {custodia.map((c) => (
                  <div
                    key={c.key}
                    className={`${c.bar} h-full transition-[width] duration-1000 ease-out motion-reduce:transition-none`}
                    style={{ width: ready ? `${(c.n / totalMachines) * 100}%` : '0%' }}
                  />
                ))}
              </div>

              <ul className="mt-5 grid grid-cols-2 gap-x-6 gap-y-4 sm:grid-cols-4">
                {custodia.map((c) => (
                  <li key={c.key}>
                    <p className="flex items-center gap-2 text-xs text-slate-500">
                      <span aria-hidden="true" className={`h-2 w-2 rounded-full ${c.dot}`} />
                      {c.label}
                    </p>
                    <p className="mt-1 text-2xl font-black tabular-nums text-slate-900">{c.n}</p>
                    <p className="text-[11px] tabular-nums text-slate-400">{Math.round((c.n / totalMachines) * 100)}%</p>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>

        <section aria-labelledby="hm-abertos" className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-5">
          <div className="flex items-baseline justify-between gap-2">
            <h3 id="hm-abertos" className="text-[15px] font-extrabold text-slate-900">Chamados em aberto</h3>
            <span className="text-xs tabular-nums text-slate-500">{abertos.length}</span>
          </div>

          {abertos.length === 0 ? (
            <p className="mt-4 flex items-center justify-center gap-2 rounded-xl border border-dashed border-slate-300 px-4 py-8 text-sm text-slate-500">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" aria-hidden="true" />
              Nenhum chamado em aberto.
            </p>
          ) : (
            <ul className="mt-4 space-y-2">
              {abertos.slice(0, 5).map((t) => (
                <li key={t.id} className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3">
                  <div className="flex min-w-0 items-center gap-2.5">
                    <span className="flex-shrink-0 rounded-lg bg-emerald-100 p-2 text-emerald-700">
                      <Navigation className="h-4 w-4" aria-hidden="true" />
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-bold text-slate-900">{t.merchantName}</p>
                      <p className="truncate text-[11px] text-slate-500">
                        {TIPO_CHAMADO[t.type]} · SLA {t.allocatedSlaMinutes} min
                      </p>
                    </div>
                  </div>
                  <span className={`flex-shrink-0 rounded-full border px-2.5 py-0.5 text-[10px] font-extrabold uppercase tracking-wider ${PRIORIDADE[t.priority].cls}`}>
                    {PRIORIDADE[t.priority].label}
                  </span>
                </li>
              ))}
              {abertos.length > 5 && (
                <li className="pt-1 text-center text-xs text-slate-500">+ {abertos.length - 5} outros chamados</li>
              )}
            </ul>
          )}
        </section>
      </motion.div>

      {/* Ranking */}
      <motion.section {...enter(3)} aria-labelledby="hm-ranking" className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div>
          <h3 id="hm-ranking" className="flex items-center gap-2 text-[15px] font-extrabold text-slate-900">
            <Award className="h-4 w-4 text-emerald-600" aria-hidden="true" />
            Ranking de produtividade
          </h3>
          <p className="mt-0.5 text-xs text-slate-500">Ordenado pelo percentual da meta diária.</p>
        </div>

        {ranking.length === 0 ? (
          <p className="rounded-xl border border-dashed border-slate-300 px-4 py-8 text-center text-sm text-slate-500">
            Nenhum agente cadastrado ainda.
          </p>
        ) : (
          <ol className="space-y-2">
            {ranking.map((agent, idx) => {
              const p = pct(agent.dailyGoal.completed, agent.dailyGoal.target);
              const st = STATUS_AGENTE[grupoDoStatus(agent.status)];
              return (
                <li
                  key={agent.id}
                  className="grid grid-cols-[auto_1fr_auto] items-center gap-x-3 gap-y-2 rounded-xl border border-slate-200 bg-slate-50 p-3.5 transition-colors hover:border-emerald-300 sm:grid-cols-[1.5rem_minmax(0,1.1fr)_minmax(0,1.4fr)_9rem] sm:gap-x-4"
                >
                  <span className="w-6 text-center font-mono text-base font-black tabular-nums text-emerald-700">{idx + 1}</span>

                  <div className="flex min-w-0 items-center gap-3">
                    <img src={agent.avatarUrl} alt="" className="h-9 w-9 flex-shrink-0 rounded-full object-cover ring-2 ring-emerald-500/30" />
                    <div className="min-w-0">
                      <p className="truncate text-sm font-bold text-slate-900">{agent.name}</p>
                      <p className="truncate text-[11px] text-slate-500">{agent.franchiseName}</p>
                    </div>
                  </div>

                  <span className={`flex items-center gap-1.5 justify-self-end rounded-full border px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider sm:order-last ${st.cls}`}>
                    <span aria-hidden="true" className={`h-1.5 w-1.5 rounded-full ${st.dot}`} />
                    {st.label}
                  </span>

                  <div className="col-span-3 flex items-center gap-3 sm:col-span-1">
                    <div
                      className="h-2 flex-1 overflow-hidden rounded-full bg-slate-200"
                      role="progressbar"
                      aria-label={`Meta diária de ${agent.name}`}
                      aria-valuenow={p}
                      aria-valuemin={0}
                      aria-valuemax={100}
                    >
                      <div
                        className="h-full rounded-full bg-emerald-500 transition-[width] duration-1000 ease-out motion-reduce:transition-none"
                        style={{ width: ready ? `${p}%` : '0%' }}
                      />
                    </div>
                    <span className="w-24 flex-shrink-0 text-right text-xs tabular-nums text-slate-600">
                      <span className="font-bold text-slate-900">
                        {agent.dailyGoal.completed}/{agent.dailyGoal.target}
                      </span>{' '}
                      ({p}%)
                    </span>
                  </div>
                </li>
              );
            })}
          </ol>
        )}
      </motion.section>
    </div>
  );
};
