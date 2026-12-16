-- BR Comunicações — banco do painel (/admin)
-- Só usuários da tabela "equipe" (Guilherme e Rafa) leem e escrevem.
-- O site público lê apenas resultados marcados como "mostrar_no_site".

create table if not exists public.equipe (
  user_id uuid primary key references auth.users(id) on delete cascade,
  nome text not null,
  criado_em timestamptz not null default now()
);

create or replace function public.is_equipe()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.equipe where user_id = auth.uid());
$$;

create table if not exists public.clientes (
  id uuid primary key default gen_random_uuid(),
  nome text not null,
  segmento text,
  instagram text,
  contato text,
  servicos text[] not null default '{}',
  valor_mensal numeric(10,2),
  dia_pagamento smallint check (dia_pagamento between 1 and 31),
  programado_ate date,
  videos_ate date,
  observacoes text,
  ativo boolean not null default true,
  criado_em timestamptz not null default now()
);

create table if not exists public.tarefas (
  id uuid primary key default gen_random_uuid(),
  cliente_id uuid references public.clientes(id) on delete set null,
  titulo text not null,
  etapa text not null default 'a_fazer' check (etapa in ('a_fazer','em_producao','aprovacao','programado','concluido')),
  prazo date,
  prioridade text not null default 'normal' check (prioridade in ('baixa','normal','alta')),
  responsavel uuid references public.equipe(user_id) on delete set null,
  concluido_em timestamptz,
  criado_em timestamptz not null default now()
);

create table if not exists public.resultados (
  id uuid primary key default gen_random_uuid(),
  cliente_id uuid not null references public.clientes(id) on delete cascade,
  mes date not null,
  seguidores integer,
  alcance integer,
  mensagens integer,
  destaque text,
  mostrar_no_site boolean not null default false,
  criado_em timestamptz not null default now(),
  unique (cliente_id, mes)
);

alter table public.equipe enable row level security;
alter table public.clientes enable row level security;
alter table public.tarefas enable row level security;
alter table public.resultados enable row level security;

create policy "equipe ve equipe" on public.equipe for select to authenticated using (public.is_equipe());
create policy "equipe gerencia clientes" on public.clientes for all to authenticated using (public.is_equipe()) with check (public.is_equipe());
create policy "equipe gerencia tarefas" on public.tarefas for all to authenticated using (public.is_equipe()) with check (public.is_equipe());
create policy "equipe gerencia resultados" on public.resultados for all to authenticated using (public.is_equipe()) with check (public.is_equipe());

-- Vitrine pública: só nome/segmento/instagram do cliente e números marcados para o site. Nunca valores.
create or replace view public.vitrine with (security_invoker = false) as
  select r.id, c.nome, c.segmento, c.instagram, r.mes, r.seguidores, r.alcance, r.mensagens, r.destaque
  from public.resultados r join public.clientes c on c.id = r.cliente_id
  where r.mostrar_no_site and c.ativo;
revoke all on public.vitrine from anon, authenticated;
grant select on public.vitrine to anon, authenticated;

-- Site público (migração site_publico)
alter table public.clientes add column if not exists publico boolean not null default false;
alter table public.clientes add column if not exists descricao text;
alter table public.clientes add column if not exists reels text[] not null default '{}';
-- Funções públicas: site_clientes() e vitrine() (com cliente_id), ambas só com clientes publico e ativo.
