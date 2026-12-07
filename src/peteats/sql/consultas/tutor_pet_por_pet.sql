SELECT tp.id_usuario, u.nome AS nome_usuario, u.email, tp.id_pet, tp.tipo_permissao, tp.data_inicio
FROM peteats.tutor_pet tp
INNER JOIN peteats.usuario u ON u.id_usuario = tp.id_usuario
WHERE tp.id_pet = %(id_pet)s
ORDER BY tp.data_inicio ASC, u.nome ASC;
