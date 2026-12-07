SELECT
    rc.id_consumo,
    rc.id_dispositivo,
    rc.id_pet,
    rc.tipo_alimento,
    rc.data_hora_inicio,
    rc.data_hora_fim,
    rc.quantidade_consumida_gramas
FROM peteats.registro_consumo rc
WHERE (%(id_pet)s::integer IS NULL OR rc.id_pet = %(id_pet)s::integer)
  AND (%(id_dispositivo)s::integer IS NULL OR rc.id_dispositivo = %(id_dispositivo)s::integer)
  AND (%(tipo_alimento)s::text IS NULL OR rc.tipo_alimento = %(tipo_alimento)s::text)
ORDER BY rc.data_hora_inicio DESC, rc.id_consumo DESC
LIMIT %(limite)s OFFSET %(deslocamento)s;
