INSERT INTO peteats.dispositivo (mac_address, modelo, firmware_versao, data_ativacao)
VALUES (%(mac_address)s, %(modelo)s, %(firmware_versao)s, %(data_ativacao)s)
RETURNING id_dispositivo, mac_address, modelo, firmware_versao, data_ativacao;
