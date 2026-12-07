INSERT INTO peteats.tutor_pet (id_usuario, id_pet, tipo_permissao, data_inicio)
VALUES (%(id_usuario)s, %(id_pet)s, %(tipo_permissao)s, %(data_inicio)s)
RETURNING id_usuario, id_pet, tipo_permissao, data_inicio;
