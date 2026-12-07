DELETE FROM peteats.dispositivo
WHERE id_dispositivo = %(id_dispositivo)s
RETURNING id_dispositivo;
