SELECT id_usuario, nome, email, telefone, data_criacao
FROM peteats.usuario
WHERE (%(nome)s::text IS NULL OR nome ILIKE '%%' || %(nome)s::text || '%%')
  AND (%(email)s::text IS NULL OR email ILIKE '%%' || %(email)s::text || '%%')
ORDER BY id_usuario ASC
LIMIT %(limite)s OFFSET %(deslocamento)s;
