INSERT INTO peteats.usuario (nome, email, hash_senha, telefone)
VALUES (%(nome)s, %(email)s, %(hash_senha)s, %(telefone)s)
RETURNING id_usuario, nome, email, telefone, data_criacao;
