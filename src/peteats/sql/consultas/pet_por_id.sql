SELECT id_pet, nome, especie, raca, data_nascimento, peso_kg
FROM peteats.pet
WHERE id_pet = %(id_pet)s;
