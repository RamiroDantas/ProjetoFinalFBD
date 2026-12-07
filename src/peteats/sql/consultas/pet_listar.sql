SELECT id_pet, nome, especie, raca, data_nascimento, peso_kg
FROM peteats.pet
WHERE (%(especie)s::text IS NULL OR especie = %(especie)s::text)
  AND (%(nome)s::text IS NULL OR nome ILIKE '%%' || %(nome)s::text || '%%')
ORDER BY id_pet ASC
LIMIT %(limite)s OFFSET %(deslocamento)s;
