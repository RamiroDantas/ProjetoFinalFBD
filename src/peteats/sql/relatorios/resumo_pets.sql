SELECT
    id_pet,
    nome_pet,
    especie,
    raca,
    quantidade_eventos,
    total_racao_consumida_gramas,
    total_agua_registrada,
    ultimo_consumo,
    meta_diaria_racao_gramas,
    meta_diaria_agua_ml,
    tutores
FROM peteats.vw_resumo_pet
WHERE (%(especie)s::text IS NULL OR especie = %(especie)s)
ORDER BY nome_pet, id_pet;
