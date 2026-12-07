-- LEFT JOIN para incluir pets sem consumo (aparecem quando os minimos sao 0)
SELECT
    p.id_pet,
    p.nome AS nome_pet,
    p.especie,
    COUNT(rc.id_consumo) AS total_eventos,
    COALESCE(SUM(rc.quantidade_consumida_gramas), 0) AS total_consumido_gramas
FROM peteats.pet p
LEFT JOIN peteats.registro_consumo rc ON rc.id_pet = p.id_pet
GROUP BY p.id_pet, p.nome, p.especie
HAVING COUNT(rc.id_consumo) >= %(minimo_eventos)s
   AND COALESCE(SUM(rc.quantidade_consumida_gramas), 0) >= %(consumo_minimo)s
ORDER BY total_consumido_gramas DESC, p.nome ASC;
