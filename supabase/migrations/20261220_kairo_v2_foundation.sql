-- Kairo v2 canonical foundation
-- PROPOSAL ONLY: run only after review in Supabase.
-- Non-destructive: creates new tables alongside existing boussole_data.

create extension if not exists pgcrypto;

create table if not exists kairo_migration_snapshots (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  schema_version text not null,
  source text not null default 'boussole_v1',
  payload jsonb not null,
  created_at timestamptz not null default now()
);

create table if not exists kairo_life_areas (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  parent_id uuid references kairo_life_areas(id) on delete set null,
  slug text not null,
  name text not null,
  kind text not null default 'DOMAIN',
  weight numeric,
  color text,
  icon text,
  active boolean not null default true,
  sort_order integer not null default 0,
  legacy_source_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, slug)
);

create table if not exists kairo_goals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  parent_goal_id uuid references kairo_goals(id) on delete set null,
  title text not null,
  description text,
  horizon text not null default 'MID',
  status text not null default 'ACTIVE',
  explicit_priority integer,
  target_date date,
  desired_outcome text,
  success_criteria text,
  legacy_source_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists kairo_goal_area_links (
  goal_id uuid not null references kairo_goals(id) on delete cascade,
  area_id uuid not null references kairo_life_areas(id) on delete cascade,
  contribution_weight numeric,
  is_primary boolean not null default false,
  primary key(goal_id, area_id)
);

create table if not exists kairo_projects (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  name text not null,
  description text,
  status text not null default 'ACTIVE',
  portfolio_priority integer,
  maturity text,
  dominant_objective text,
  intended_weekly_minutes integer,
  last_activity_at timestamptz,
  legacy_source_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists kairo_project_goal_links (
  project_id uuid not null references kairo_projects(id) on delete cascade,
  goal_id uuid not null references kairo_goals(id) on delete cascade,
  contribution_weight numeric,
  is_primary boolean not null default false,
  primary key(project_id, goal_id)
);

create table if not exists kairo_milestones (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references kairo_projects(id) on delete cascade,
  title text not null,
  description text,
  status text not null default 'TODO',
  sequence integer not null default 0,
  target_date date,
  acceptance_criteria text,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists kairo_project_workspaces (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references kairo_projects(id) on delete cascade,
  workspace_type text not null,
  label text,
  url text not null,
  role text,
  is_primary boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists kairo_project_states (
  project_id uuid primary key references kairo_projects(id) on delete cascade,
  dominant_objective text,
  maturity text,
  current_milestone_id uuid references kairo_milestones(id) on delete set null,
  progress_signal text,
  next_best_action text,
  blocker text,
  blocker_owner text,
  project_status text,
  source_system text,
  source_updated_at timestamptz,
  synced_at timestamptz not null default now()
);

create table if not exists kairo_locations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  name text not null,
  latitude double precision not null,
  longitude double precision not null,
  radius_m integer not null default 150,
  default_area_id uuid references kairo_life_areas(id) on delete set null,
  visit_count integer not null default 0,
  trusted boolean not null default false,
  legacy_source_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists kairo_time_segments (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid(),
  start_at timestamptz not null,
  end_at timestamptz not null,
  status text not null default 'INFERRED',
  source_summary text,
  confidence numeric,
  primary_area_id uuid references kairo_life_areas(id) on delete set null,
  project_id uuid references kairo_projects(id) on delete set null,
  goal_id uuid references kairo_goals(id) on delete set null,
  location_id uuid references kairo_locations(id) on delete set null,
  activity_label text,
  notes text,
  legacy_source_id text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check(end_at > start_at)
);

create table if not exists kairo_time_segment_area_links (
  time_segment_id uuid not null references kairo_time_segments(id) on delete cascade,
  area_id uuid not null references kairo_life_areas(id) on delete cascade,
  role text not null default 'CONTEXT',
  allocation_weight numeric,
  primary key(time_segment_id, area_id),
  check(allocation_weight is null or (allocation_weight >= 0 and allocation_weight <= 1))
);

create index if not exists idx_kairo_goals_user on kairo_goals(user_id);
create index if not exists idx_kairo_projects_user on kairo_projects(user_id);
create index if not exists idx_kairo_time_segments_user_time on kairo_time_segments(user_id, start_at, end_at);
create index if not exists idx_kairo_locations_user on kairo_locations(user_id);

-- RLS
alter table kairo_migration_snapshots enable row level security;
alter table kairo_life_areas enable row level security;
alter table kairo_goals enable row level security;
alter table kairo_projects enable row level security;
alter table kairo_locations enable row level security;
alter table kairo_time_segments enable row level security;

-- Tables whose ownership is inherited through FK are protected through joins in later policies.
-- Start with direct-user tables; review all child-table policies before production activation.

do $$
declare
  t text;
begin
  foreach t in array array[
    'kairo_migration_snapshots',
    'kairo_life_areas',
    'kairo_goals',
    'kairo_projects',
    'kairo_locations',
    'kairo_time_segments'
  ]
  loop
    execute format(
      'drop policy if exists %I on %I',
      t || '_own_rows',
      t
    );
    execute format(
      'create policy %I on %I for all using (user_id = auth.uid()) with check (user_id = auth.uid())',
      t || '_own_rows',
      t
    );
  end loop;
end $$;

-- IMPORTANT:
-- Child tables (links, milestones, workspaces, project_states) need explicit join-based RLS
-- before any production client is allowed to query them directly.
-- This file intentionally stops before unsafe blanket exposure.
