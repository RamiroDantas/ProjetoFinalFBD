INSERT INTO peteats.usuario (id_usuario, nome, email, hash_senha, telefone, data_criacao)
OVERRIDING SYSTEM VALUE VALUES
    (1,  'Ana Souza',       'ana@email.com',      'hash_ana_001',      '85990000001', '2026-09-01 08:00:00'),
    (2,  'Bruno Lima',      'bruno@email.com',    'hash_bruno_002',    '85990000002', '2026-09-01 08:10:00'),
    (3,  'Carla Mendes',    'carla@email.com',    'hash_carla_003',    '85990000003', '2026-09-02 09:00:00'),
    (4,  'Diego Alves',     'diego@email.com',    'hash_diego_004',    '85990000004', '2026-09-02 09:20:00'),
    (5,  'Eduarda Rocha',   'eduarda@email.com',  'hash_eduarda_005',  '85990000005', '2026-09-03 10:00:00'),
    (6,  'Felipe Costa',    'felipe@email.com',   'hash_felipe_006',   '85990000006', '2026-09-03 10:30:00'),
    (7,  'Gabriela Nunes',  'gabriela@email.com', 'hash_gabriela_007', '85990000007', '2026-09-04 11:00:00'),
    (8,  'Heitor Martins',  'heitor@email.com',   'hash_heitor_008',   '85990000008', '2026-09-04 11:30:00'),
    (9,  'Isabela Freitas', 'isabela@email.com',  'hash_isabela_009',  '85990000009', '2026-09-05 12:00:00'),
    (10, 'Joao Pedro',      'joao@email.com',     'hash_joao_010',     '85990000010', '2026-09-05 12:30:00')
ON CONFLICT DO NOTHING;

INSERT INTO peteats.pet (id_pet, nome, especie, raca, data_nascimento, peso_kg)
OVERRIDING SYSTEM VALUE VALUES
    (1,  'Thor',  'Cao',  'Labrador',         '2022-03-10', 28.50),
    (2,  'Mimi',  'Gato', 'Siamês',           '2023-05-14',  4.20),
    (3,  'Bidu',  'Cao',  'Poodle',           '2021-11-20',  8.10),
    (4,  'Luna',  'Gato', 'Persa',            '2022-08-02',  4.80),
    (5,  'Max',   'Cao',  'Golden Retriever', '2020-01-15', 31.20),
    (6,  'Nina',  'Gato', 'SRD',              '2024-02-18',  3.60),
    (7,  'Bob',   'Cao',  'Beagle',           '2021-06-09', 12.40),
    (8,  'Mel',   'Gato', 'Angora',           '2023-09-25',  3.90),
    (9,  'Rex',   'Cao',  'Pastor Alemao',    '2019-12-01', 34.00),
    (10, 'Amora', 'Gato', 'SRD',              '2024-04-11',  3.30)
ON CONFLICT DO NOTHING;

INSERT INTO peteats.tutor_pet (id_usuario, id_pet, tipo_permissao, data_inicio) VALUES
    (1,  1,  'Principal',     '2026-09-01'),
    (2,  2,  'Principal',     '2026-09-01'),
    (3,  3,  'Principal',     '2026-09-02'),
    (4,  4,  'Principal',     '2026-09-02'),
    (5,  5,  'Principal',     '2026-09-03'),
    (6,  6,  'Principal',     '2026-09-03'),
    (7,  7,  'Principal',     '2026-09-04'),
    (8,  8,  'Principal',     '2026-09-04'),
    (9,  9,  'Principal',     '2026-09-05'),
    (10, 10, 'Principal',     '2026-09-05'),
    (2,  1,  'Convidado',     '2026-09-06'),
    (1,  2,  'Compartilhado', '2026-09-06')
ON CONFLICT DO NOTHING;

INSERT INTO peteats.dispositivo (id_dispositivo, mac_address, modelo, firmware_versao, data_ativacao)
OVERRIDING SYSTEM VALUE VALUES
    (1,  '00:1A:2B:3C:4D:01', 'PETEATS One',  '1.0.0', '2026-09-01'),
    (2,  '00:1A:2B:3C:4D:02', 'PETEATS One',  '1.0.1', '2026-09-01'),
    (3,  '00:1A:2B:3C:4D:03', 'PETEATS Pro',  '1.1.0', '2026-09-02'),
    (4,  '00:1A:2B:3C:4D:04', 'PETEATS Pro',  '1.1.0', '2026-09-02'),
    (5,  '00:1A:2B:3C:4D:05', 'PETEATS One',  '1.0.2', '2026-09-03'),
    (6,  '00:1A:2B:3C:4D:06', 'PETEATS Mini', '1.0.0', '2026-09-03'),
    (7,  '00:1A:2B:3C:4D:07', 'PETEATS Mini', '1.0.1', '2026-09-04'),
    (8,  '00:1A:2B:3C:4D:08', 'PETEATS Pro',  '1.2.0', '2026-09-04'),
    (9,  '00:1A:2B:3C:4D:09', 'PETEATS One',  '1.0.2', '2026-09-05'),
    (10, '00:1A:2B:3C:4D:10', 'PETEATS Mini', '1.0.1', '2026-09-05')
ON CONFLICT DO NOTHING;

INSERT INTO peteats.plano_dieta (id_dieta, id_pet, meta_comida_gramas, meta_agua_ml, data_vigencia, ativo)
OVERRIDING SYSTEM VALUE VALUES
    (1,  1,  350.00, 1500.00, '2026-09-01', TRUE),
    (2,  2,   65.00,  250.00, '2026-09-01', TRUE),
    (3,  3,  140.00,  700.00, '2026-09-02', TRUE),
    (4,  4,   70.00,  300.00, '2026-09-02', TRUE),
    (5,  5,  400.00, 1800.00, '2026-09-03', TRUE),
    (6,  6,   55.00,  220.00, '2026-09-03', TRUE),
    (7,  7,  180.00,  900.00, '2026-09-04', TRUE),
    (8,  8,   60.00,  260.00, '2026-09-04', TRUE),
    (9,  9,  420.00, 2000.00, '2026-09-05', TRUE),
    (10, 10,  50.00,  200.00, '2026-09-05', TRUE)
ON CONFLICT DO NOTHING;

INSERT INTO peteats.registro_consumo
    (id_consumo, id_dispositivo, id_pet, tipo_alimento, data_hora_inicio, data_hora_fim, quantidade_consumida_gramas)
OVERRIDING SYSTEM VALUE VALUES
    (1,  1,  1,  'Racao', '2026-09-10 07:00:00', '2026-09-10 07:05:00', 120.00),
    (2,  2,  2,  'Racao', '2026-09-10 07:15:00', '2026-09-10 07:18:00',  25.00),
    (3,  3,  3,  'Agua',  '2026-09-10 08:00:00', '2026-09-10 08:02:00', 100.00),
    (4,  4,  4,  'Racao', '2026-09-10 08:20:00', '2026-09-10 08:24:00',  30.00),
    (5,  5,  5,  'Racao', '2026-09-10 09:00:00', '2026-09-10 09:06:00', 150.00),
    (6,  6,  6,  'Agua',  '2026-09-10 09:30:00', '2026-09-10 09:33:00',  80.00),
    (7,  7,  7,  'Racao', '2026-09-10 10:00:00', '2026-09-10 10:04:00',  70.00),
    (8,  8,  8,  'Agua',  '2026-09-10 10:30:00', '2026-09-10 10:34:00',  90.00),
    (9,  9,  9,  'Racao', '2026-09-10 11:00:00', '2026-09-10 11:07:00', 160.00),
    (10, 10, 10, 'Racao', '2026-09-10 11:30:00', '2026-09-10 11:33:00',  20.00)
ON CONFLICT DO NOTHING;

-- acerta as sequencias para nao colidir com os ids fixos acima
SELECT setval(
    pg_get_serial_sequence('peteats.usuario', 'id_usuario'),
    COALESCE((SELECT MAX(id_usuario) FROM peteats.usuario), 1),
    EXISTS (SELECT 1 FROM peteats.usuario)
);
SELECT setval(
    pg_get_serial_sequence('peteats.pet', 'id_pet'),
    COALESCE((SELECT MAX(id_pet) FROM peteats.pet), 1),
    EXISTS (SELECT 1 FROM peteats.pet)
);
SELECT setval(
    pg_get_serial_sequence('peteats.dispositivo', 'id_dispositivo'),
    COALESCE((SELECT MAX(id_dispositivo) FROM peteats.dispositivo), 1),
    EXISTS (SELECT 1 FROM peteats.dispositivo)
);
SELECT setval(
    pg_get_serial_sequence('peteats.plano_dieta', 'id_dieta'),
    COALESCE((SELECT MAX(id_dieta) FROM peteats.plano_dieta), 1),
    EXISTS (SELECT 1 FROM peteats.plano_dieta)
);
SELECT setval(
    pg_get_serial_sequence('peteats.registro_consumo', 'id_consumo'),
    COALESCE((SELECT MAX(id_consumo) FROM peteats.registro_consumo), 1),
    EXISTS (SELECT 1 FROM peteats.registro_consumo)
);
