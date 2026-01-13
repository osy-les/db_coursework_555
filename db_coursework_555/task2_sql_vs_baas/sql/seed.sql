
INSERT INTO app_users (email, full_name) VALUES
  ('owner@example.com', 'Иван Владелец'),
  ('resident@example.com', 'Анна Резидент'),
  ('guest@example.com', 'Петр Гость')
ON CONFLICT DO NOTHING;

WITH u AS (
  SELECT id, email FROM app_users
),
h AS (
  INSERT INTO homes (name, address)
  VALUES ('Дом №1', 'г. Казань, ул. Примерная, 1')
  ON CONFLICT DO NOTHING
  RETURNING id
)
INSERT INTO home_members (home_id, user_id, role)
SELECT
  (SELECT id FROM homes WHERE name='Дом №1' LIMIT 1) as home_id,
  u.id,
  CASE u.email
    WHEN 'owner@example.com' THEN 'owner'::home_role
    WHEN 'resident@example.com' THEN 'resident'::home_role
    ELSE 'guest'::home_role
  END
FROM u
ON CONFLICT DO NOTHING;

INSERT INTO rooms (home_id, name, floor)
SELECT (SELECT id FROM homes WHERE name='Дом №1' LIMIT 1), x.name, x.floor
FROM (VALUES
  ('Гостиная', 1),
  ('Кухня', 1),
  ('Спальня', 2)
) AS x(name, floor)
ON CONFLICT DO NOTHING;

-- devices
INSERT INTO devices (room_id, name, type, serial, state)
SELECT r.id, d.name, d.type::device_type, d.serial, d.state::jsonb
FROM rooms r
JOIN (VALUES
  ('Гостиная', 'Люстра', 'lamp', 'LAMP-001', '{"power": false, "brightness": 20}'),
  ('Гостиная', 'Датчик движения', 'sensor', 'SENS-001', '{"motion": false}'),
  ('Кухня', 'Розетка чайника', 'socket', 'SOCK-001', '{"power": false}')
) AS d(room_name, name, type, serial, state)
ON r.name = d.room_name
ON CONFLICT DO NOTHING;

-- rules: motion -> turn on lamp
INSERT INTO automation_rules (home_id, name, status, trigger, action, created_by)
VALUES (
  (SELECT id FROM homes WHERE name='Дом №1' LIMIT 1),
  'Включать люстру при движении',
  'enabled',
  jsonb_build_object(
    'deviceSerial', 'SENS-001',
    'event', 'motion',
    'equals', true
  ),
  jsonb_build_object(
    'deviceSerial', 'LAMP-001',
    'set', jsonb_build_object('power', true, 'brightness', 60)
  ),
  (SELECT id FROM app_users WHERE email='owner@example.com' LIMIT 1)
)
ON CONFLICT DO NOTHING;
