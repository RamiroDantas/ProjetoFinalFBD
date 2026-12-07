INSERT INTO peteats.plano_dieta (id_pet, meta_comida_gramas, meta_agua_ml, data_vigencia, ativo)
VALUES (%(id_pet)s, %(meta_comida_gramas)s, %(meta_agua_ml)s, %(data_vigencia)s, %(ativo)s)
RETURNING id_dieta, id_pet, meta_comida_gramas, meta_agua_ml, data_vigencia, ativo;
