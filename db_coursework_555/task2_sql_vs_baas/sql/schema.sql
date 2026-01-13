
-- SmartHome DB (PostgreSQL)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS app_users (
  id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email        TEXT NOT NULL UNIQUE,
  full_name    TEXT NOT NULL,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS homes (
  id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name         TEXT NOT NULL,
  address      TEXT,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Роль пользователя в доме
DO $$ BEGIN
  CREATE TYPE home_role AS ENUM ('owner', 'resident', 'guest');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS home_members (
  home_id      UUID NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  user_id      UUID NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
  role         home_role NOT NULL,
  added_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (home_id, user_id)
);

CREATE TABLE IF NOT EXISTS rooms (
  id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  home_id      UUID NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  name         TEXT NOT NULL,
  floor        INT,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(home_id, name)
);

DO $$ BEGIN
  CREATE TYPE device_type AS ENUM ('lamp', 'sensor', 'socket');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS devices (
  id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  room_id      UUID NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
  name         TEXT NOT NULL,
  type         device_type NOT NULL,
  serial       TEXT UNIQUE,
  state        JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(room_id, name)
);

-- Сценарий автоматизации
DO $$ BEGIN
  CREATE TYPE rule_status AS ENUM ('enabled', 'disabled');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS automation_rules (
  id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  home_id        UUID NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  name           TEXT NOT NULL,
  status         rule_status NOT NULL DEFAULT 'enabled',
  trigger        JSONB NOT NULL, -- например: { "deviceId": "...", "event": "motion", "equals": true }
  action         JSONB NOT NULL, -- например: { "deviceId": "...", "set": { "power": true } }
  created_by     UUID NOT NULL REFERENCES app_users(id) ON DELETE RESTRICT,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_rules_home_status ON automation_rules(home_id, status);

-- Журнал событий
CREATE TABLE IF NOT EXISTS event_logs (
  id            BIGSERIAL PRIMARY KEY,
  home_id        UUID NOT NULL REFERENCES homes(id) ON DELETE CASCADE,
  device_id      UUID REFERENCES devices(id) ON DELETE SET NULL,
  event_type     TEXT NOT NULL,
  payload        JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_event_home_time ON event_logs(home_id, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_devices_room ON devices(room_id);
