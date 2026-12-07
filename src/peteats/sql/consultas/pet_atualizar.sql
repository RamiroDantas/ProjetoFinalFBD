UPDATE peteats.pet
SET nome = COALESCE(%(nome)s, nome),
    especie = COALESCE(%(especie)s, especie),
    raca = CASE WHEN %(atualizar_raca)s THEN %(raca)s ELSE raca END,
    data_nascimento = CASE WHEN %(atualizar_data_nascimento)s THEN %(data_nascimento)s ELSE data_nascimento END,
    peso_kg = CASE WHEN %(atualizar_peso_kg)s THEN %(peso_kg)s ELSE peso_kg END
WHERE id_pet = %(id_pet)s
RETURNING id_pet, nome, especie, raca, data_nascimento, peso_kg;
