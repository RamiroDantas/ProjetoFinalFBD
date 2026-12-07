SELECT
    rc.tipo_alimento,
    COUNT(*) AS numero_registros,
    ROUND(AVG(rc.quantidade_consumida_gramas), 2) AS media_consumida,
    MAX(rc.quantidade_consumida_gramas) AS maior_consumo,
    MIN(rc.quantidade_consumida_gramas) AS menor_consumo
FROM peteats.registro_consumo rc
GROUP BY rc.tipo_alimento
HAVING COUNT(*) >= %(minimo_registros)s
ORDER BY rc.tipo_alimento ASC;
