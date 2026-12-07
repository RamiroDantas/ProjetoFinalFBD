INSERT INTO peteats.registro_consumo (
    id_dispositivo,
    id_pet,
    tipo_alimento,
    data_hora_inicio,
    data_hora_fim,
    quantidade_consumida_gramas
)
VALUES (
    %(id_dispositivo)s,
    %(id_pet)s,
    %(tipo_alimento)s,
    %(data_hora_inicio)s,
    %(data_hora_fim)s,
    %(quantidade_consumida_gramas)s
)
RETURNING
    id_consumo,
    id_dispositivo,
    id_pet,
    tipo_alimento,
    data_hora_inicio,
    data_hora_fim,
    quantidade_consumida_gramas;
