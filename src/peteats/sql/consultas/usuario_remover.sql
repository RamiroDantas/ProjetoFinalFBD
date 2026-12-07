DELETE FROM peteats.usuario
WHERE id_usuario = %(id_usuario)s
RETURNING id_usuario;
