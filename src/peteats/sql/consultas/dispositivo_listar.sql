SELECT id_dispositivo, mac_address, modelo, firmware_versao, data_ativacao
FROM peteats.dispositivo
WHERE (%(modelo)s::text IS NULL OR modelo ILIKE '%%' || %(modelo)s::text || '%%')
  AND (%(firmware_versao)s::text IS NULL OR firmware_versao = %(firmware_versao)s::text)
ORDER BY id_dispositivo ASC
LIMIT %(limite)s OFFSET %(deslocamento)s;
