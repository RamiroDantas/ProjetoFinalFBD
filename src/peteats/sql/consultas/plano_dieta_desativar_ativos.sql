UPDATE peteats.plano_dieta
SET ativo = FALSE
WHERE id_pet = %(id_pet)s AND ativo = TRUE;
