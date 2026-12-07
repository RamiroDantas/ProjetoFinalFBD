SELECT id_usuario, nome, email, telefone, data_criacao
FROM peteats.usuario
WHERE email = %(email)s;
