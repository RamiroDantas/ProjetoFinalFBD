SELECT
    p.id_pet,
    p.nome AS nome_pet,
    pd.meta_comida_gramas,
    COALESCE(SUM(rc.quantidade_consumida_gramas), 0) AS racao_registrada_gramas,
    pd.meta_comida_gramas - COALESCE(SUM(rc.quantidade_consumida_gramas), 0) AS diferenca_para_meta
FROM peteats.pet p
INNER JOIN peteats.plano_dieta pd
    ON pd.id_pet = p.id_pet AND pd.ativo = TRUE
LEFT JOIN peteats.registro_consumo rc
    ON rc.id_pet = p.id_pet AND rc.tipo_alimento = 'Racao'
GROUP BY p.id_pet, p.nome, pd.id_dieta, pd.meta_comida_gramas
ORDER BY p.nome ASC;
