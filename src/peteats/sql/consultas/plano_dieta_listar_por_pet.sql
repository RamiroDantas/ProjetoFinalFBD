SELECT id_dieta, id_pet, meta_comida_gramas, meta_agua_ml, data_vigencia, ativo
FROM peteats.plano_dieta
WHERE id_pet = %(id_pet)s
ORDER BY ativo DESC, data_vigencia DESC, id_dieta DESC;
