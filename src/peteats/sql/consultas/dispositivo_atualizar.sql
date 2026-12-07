UPDATE peteats.dispositivo
SET modelo = COALESCE(%(modelo)s, modelo),
    firmware_versao = COALESCE(%(firmware_versao)s, firmware_versao)
WHERE id_dispositivo = %(id_dispositivo)s
RETURNING id_dispositivo, mac_address, modelo, firmware_versao, data_ativacao;
