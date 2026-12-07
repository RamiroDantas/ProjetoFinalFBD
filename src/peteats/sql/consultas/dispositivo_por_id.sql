SELECT id_dispositivo, mac_address, modelo, firmware_versao, data_ativacao
FROM peteats.dispositivo
WHERE id_dispositivo = %(id_dispositivo)s;
