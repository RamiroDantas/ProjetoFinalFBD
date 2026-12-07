SELECT id_usuario, nome, email, telefone, data_criacao
FROM peteats.usuario
WHERE id_usuario = %(id_usuario)s;
