DELETE FROM peteats.pet
WHERE id_pet = %(id_pet)s
RETURNING id_pet;
