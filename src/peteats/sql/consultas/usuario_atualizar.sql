UPDATE peteats.usuario
SET nome = COALESCE(%(nome)s, nome),
    email = COALESCE(%(email)s, email),
    telefone = CASE WHEN %(atualizar_telefone)s THEN %(telefone)s ELSE telefone END
WHERE id_usuario = %(id_usuario)s
RETURNING id_usuario, nome, email, telefone, data_criacao;
