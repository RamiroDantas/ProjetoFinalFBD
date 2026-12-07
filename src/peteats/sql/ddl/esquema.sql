CREATE SCHEMA IF NOT EXISTS peteats;

-- 1. USUARIO
CREATE TABLE IF NOT EXISTS peteats.usuario (
    id_usuario       INTEGER GENERATED ALWAYS AS IDENTITY,
    nome             VARCHAR(120) NOT NULL,
    email            VARCHAR(180) NOT NULL,
    hash_senha       VARCHAR(255) NOT NULL,
    telefone         VARCHAR(20),
    data_criacao     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_usuario PRIMARY KEY (id_usuario),
    CONSTRAINT uq_usuario_email UNIQUE (email),
    CONSTRAINT ck_usuario_nome CHECK (length(btrim(nome)) > 0),
    CONSTRAINT ck_usuario_email CHECK (position('@' IN email) > 1),
    CONSTRAINT ck_usuario_hash_senha CHECK (length(btrim(hash_senha)) > 0)
);

-- 2. PET
CREATE TABLE IF NOT EXISTS peteats.pet (
    id_pet           INTEGER GENERATED ALWAYS AS IDENTITY,
    nome             VARCHAR(100) NOT NULL,
    especie          VARCHAR(30) NOT NULL,
    raca             VARCHAR(80),
    data_nascimento  DATE,
    peso_kg          NUMERIC(6,2),
    CONSTRAINT pk_pet PRIMARY KEY (id_pet),
    CONSTRAINT ck_pet_nome CHECK (length(btrim(nome)) > 0),
    CONSTRAINT ck_pet_especie CHECK (especie IN ('Cao', 'Gato')),
    CONSTRAINT ck_pet_peso_kg CHECK (peso_kg IS NULL OR peso_kg > 0)
);

-- 3. TUTOR_PET (N:N entre usuario e pet)
CREATE TABLE IF NOT EXISTS peteats.tutor_pet (
    id_usuario       INTEGER NOT NULL,
    id_pet           INTEGER NOT NULL,
    tipo_permissao   VARCHAR(30) NOT NULL,
    data_inicio      DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT pk_tutor_pet PRIMARY KEY (id_usuario, id_pet),
    CONSTRAINT ck_tutor_pet_permissao CHECK (tipo_permissao IN ('Principal', 'Compartilhado', 'Convidado')),
    CONSTRAINT fk_tutor_pet_usuario FOREIGN KEY (id_usuario)
        REFERENCES peteats.usuario (id_usuario) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_tutor_pet_pet FOREIGN KEY (id_pet)
        REFERENCES peteats.pet (id_pet) ON UPDATE CASCADE ON DELETE CASCADE
);

-- 4. DISPOSITIVO
CREATE TABLE IF NOT EXISTS peteats.dispositivo (
    id_dispositivo   INTEGER GENERATED ALWAYS AS IDENTITY,
    mac_address      VARCHAR(17) NOT NULL,
    modelo           VARCHAR(80) NOT NULL,
    firmware_versao  VARCHAR(40) NOT NULL,
    data_ativacao    DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT pk_dispositivo PRIMARY KEY (id_dispositivo),
    CONSTRAINT uq_dispositivo_mac_address UNIQUE (mac_address),
    CONSTRAINT ck_dispositivo_mac_address CHECK (mac_address ~* '^([0-9A-F]{2}:){5}[0-9A-F]{2}$'),
    CONSTRAINT ck_dispositivo_modelo CHECK (length(btrim(modelo)) > 0),
    CONSTRAINT ck_dispositivo_firmware CHECK (length(btrim(firmware_versao)) > 0)
);

-- 5. PLANO_DIETA
CREATE TABLE IF NOT EXISTS peteats.plano_dieta (
    id_dieta              INTEGER GENERATED ALWAYS AS IDENTITY,
    id_pet                INTEGER NOT NULL,
    meta_comida_gramas    NUMERIC(8,2) NOT NULL,
    meta_agua_ml          NUMERIC(8,2) NOT NULL,
    data_vigencia         DATE NOT NULL DEFAULT CURRENT_DATE,
    ativo                 BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT pk_plano_dieta PRIMARY KEY (id_dieta),
    CONSTRAINT ck_plano_dieta_meta_comida CHECK (meta_comida_gramas >= 0),
    CONSTRAINT ck_plano_dieta_meta_agua CHECK (meta_agua_ml >= 0),
    CONSTRAINT fk_plano_dieta_pet FOREIGN KEY (id_pet)
        REFERENCES peteats.pet (id_pet) ON UPDATE CASCADE ON DELETE CASCADE
);

-- no maximo um plano ativo por pet
CREATE UNIQUE INDEX IF NOT EXISTS uq_plano_dieta_pet_ativo
    ON peteats.plano_dieta (id_pet)
    WHERE ativo = TRUE;

-- 6. REGISTRO_CONSUMO
CREATE TABLE IF NOT EXISTS peteats.registro_consumo (
    id_consumo                  INTEGER GENERATED ALWAYS AS IDENTITY,
    id_dispositivo              INTEGER NOT NULL,
    id_pet                      INTEGER NOT NULL,
    tipo_alimento               VARCHAR(20) NOT NULL,
    data_hora_inicio            TIMESTAMP NOT NULL,
    data_hora_fim               TIMESTAMP NOT NULL,
    quantidade_consumida_gramas NUMERIC(8,2) NOT NULL,
    CONSTRAINT pk_registro_consumo PRIMARY KEY (id_consumo),
    CONSTRAINT ck_registro_consumo_tipo CHECK (tipo_alimento IN ('Racao', 'Agua')),
    CONSTRAINT ck_registro_consumo_qtd CHECK (quantidade_consumida_gramas >= 0),
    CONSTRAINT ck_registro_consumo_periodo CHECK (data_hora_fim >= data_hora_inicio),
    CONSTRAINT fk_registro_consumo_dispositivo FOREIGN KEY (id_dispositivo)
        REFERENCES peteats.dispositivo (id_dispositivo) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_registro_consumo_pet FOREIGN KEY (id_pet)
        REFERENCES peteats.pet (id_pet) ON UPDATE CASCADE ON DELETE CASCADE
);

-- indices
CREATE INDEX IF NOT EXISTS idx_tutor_pet_pet ON peteats.tutor_pet (id_pet);
CREATE INDEX IF NOT EXISTS idx_plano_dieta_pet ON peteats.plano_dieta (id_pet);
CREATE INDEX IF NOT EXISTS idx_consumo_pet ON peteats.registro_consumo (id_pet);
CREATE INDEX IF NOT EXISTS idx_consumo_dispositivo ON peteats.registro_consumo (id_dispositivo);
CREATE INDEX IF NOT EXISTS idx_consumo_data ON peteats.registro_consumo (data_hora_inicio);

-- 7. VISAO vw_resumo_pet
-- nao existe CREATE VIEW IF NOT EXISTS, entao so cria se ainda nao existir
DO $bloco$
BEGIN
    IF to_regclass('peteats.vw_resumo_pet') IS NULL THEN
        CREATE VIEW peteats.vw_resumo_pet AS
        WITH consumo_pet AS (
            SELECT
                rc.id_pet,
                COUNT(rc.id_consumo) AS quantidade_eventos,
                COALESCE(
                    SUM(rc.quantidade_consumida_gramas) FILTER (WHERE rc.tipo_alimento = 'Racao'),
                    0
                ) AS total_racao_consumida_gramas,
                COALESCE(
                    SUM(rc.quantidade_consumida_gramas) FILTER (WHERE rc.tipo_alimento = 'Agua'),
                    0
                ) AS total_agua_registrada,
                MAX(rc.data_hora_fim) AS ultimo_consumo
            FROM peteats.registro_consumo rc
            GROUP BY rc.id_pet
        ),
        tutores_pet AS (
            SELECT
                tp.id_pet,
                STRING_AGG(DISTINCT u.nome, ', ' ORDER BY u.nome) AS tutores
            FROM peteats.tutor_pet tp
            INNER JOIN peteats.usuario u ON u.id_usuario = tp.id_usuario
            GROUP BY tp.id_pet
        )
        SELECT
            p.id_pet,
            p.nome AS nome_pet,
            p.especie,
            p.raca,
            COALESCE(cp.quantidade_eventos, 0) AS quantidade_eventos,
            COALESCE(cp.total_racao_consumida_gramas, 0) AS total_racao_consumida_gramas,
            COALESCE(cp.total_agua_registrada, 0) AS total_agua_registrada,
            cp.ultimo_consumo,
            pd.meta_comida_gramas AS meta_diaria_racao_gramas,
            pd.meta_agua_ml AS meta_diaria_agua_ml,
            tp.tutores
        FROM peteats.pet p
        LEFT JOIN consumo_pet cp ON cp.id_pet = p.id_pet
        LEFT JOIN peteats.plano_dieta pd ON pd.id_pet = p.id_pet AND pd.ativo = TRUE
        LEFT JOIN tutores_pet tp ON tp.id_pet = p.id_pet;
    END IF;
END
$bloco$;
