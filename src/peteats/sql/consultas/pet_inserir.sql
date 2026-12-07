INSERT INTO peteats.pet (nome, especie, raca, data_nascimento, peso_kg)
VALUES (%(nome)s, %(especie)s, %(raca)s, %(data_nascimento)s, %(peso_kg)s)
RETURNING id_pet, nome, especie, raca, data_nascimento, peso_kg;
