from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import Connection, errors
from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row

SQL_DIR = Path(__file__).resolve().parent / "sql"


class ErroDominio(Exception):
    pass


class NaoEncontrado(ErroDominio):

    def __init__(self, recurso: str, identificador: object) -> None:
        super().__init__(f"{recurso} não encontrado(a): {identificador}.")
        self.recurso = recurso
        self.identificador = identificador


class Duplicidade(ErroDominio):
    pass


class ReferenciaInvalida(ErroDominio):
    pass


class DadosInvalidos(ErroDominio):
    pass


class RegraNegocioError(ErroDominio):
    pass


MENSAGENS_CONSTRAINTS: dict[str, str] = {
    "pk_usuario": "Já existe um usuário com este identificador.",
    "uq_usuario_email": "Já existe um usuário cadastrado com este e-mail.",
    "ck_usuario_nome": "O nome do usuário não pode ficar em branco.",
    "ck_usuario_email": "O e-mail do usuário deve ser válido.",
    "ck_usuario_hash_senha": "O hash da senha do usuário é obrigatório.",
    "pk_pet": "Já existe um pet com este identificador.",
    "ck_pet_nome": "O nome do pet não pode ficar em branco.",
    "ck_pet_especie": "A espécie do pet deve ser 'Cao' ou 'Gato'.",
    "ck_pet_peso_kg": "O peso do pet deve ser maior que zero.",
    "pk_tutor_pet": "Este usuário já está vinculado como tutor deste pet.",
    "ck_tutor_pet_permissao": "Permissão de tutor inválida. Use 'Principal', 'Compartilhado' ou 'Convidado'.",
    "fk_tutor_pet_usuario": "O usuário tutor informado não existe.",
    "fk_tutor_pet_pet": "O pet informado para tutela não existe.",
    "pk_dispositivo": "Já existe um dispositivo com este identificador.",
    "uq_dispositivo_mac_address": "Já existe um dispositivo cadastrado com este endereço MAC.",
    "ck_dispositivo_mac_address": "O endereço MAC deve seguir o formato AA:BB:CC:DD:EE:FF.",
    "ck_dispositivo_modelo": "O modelo do dispositivo não pode ficar em branco.",
    "ck_dispositivo_firmware": "A versão do firmware não pode ficar em branco.",
    "pk_plano_dieta": "Já existe um plano de dieta com este identificador.",
    "uq_plano_dieta_pet_ativo": "Este pet já possui um plano de dieta ativo.",
    "ck_plano_dieta_meta_comida": "A meta diária de comida deve ser maior ou igual a zero.",
    "ck_plano_dieta_meta_agua": "A meta diária de água deve ser maior ou igual a zero.",
    "fk_plano_dieta_pet": "O pet informado para o plano de dieta não existe.",
    "pk_registro_consumo": "Já existe um registro de consumo com este identificador.",
    "ck_registro_consumo_tipo": "O tipo de alimento deve ser 'Racao' ou 'Agua'.",
    "ck_registro_consumo_qtd": "A quantidade consumida deve ser maior ou igual a zero.",
    "ck_registro_consumo_periodo": "A data/hora de término deve ser maior ou igual à data/hora de início.",
    "fk_registro_consumo_dispositivo": "O dispositivo informado não existe.",
    "fk_registro_consumo_pet": "O pet informado no registro de consumo não existe.",
}

# FK violada num DELETE (registro ainda referenciado). Não dá para olhar o texto do
# erro porque ele muda com o idioma do servidor, então quem remove avisa (remocao=True).
MENSAGENS_FK_REMOCAO: dict[str, str] = {
    "fk_registro_consumo_dispositivo": (
        "Não é possível remover o dispositivo pois existem registros de consumo vinculados a ele."
    ),
    "fk_registro_consumo_pet": (
        "Não é possível remover o pet pois existem registros de consumo vinculados a ele."
    ),
    "fk_plano_dieta_pet": "Não é possível remover o pet pois existem planos de dieta vinculados a ele.",
    "fk_tutor_pet_usuario": "Não é possível remover o usuário pois ele é tutor de algum pet.",
    "fk_tutor_pet_pet": "Não é possível remover o pet pois ele possui tutores vinculados.",
}


@dataclass(frozen=True)
class ConfigBanco:
    host: str
    port: int
    dbname: str
    user: str
    password: str | None = None
    sslmode: str | None = None

    @property
    def conninfo(self) -> str:
        params: dict[str, object] = {
            "host": self.host,
            "port": self.port,
            "dbname": self.dbname,
            "user": self.user,
        }
        if self.password:
            params["password"] = self.password
        if self.sslmode:
            params["sslmode"] = self.sslmode
        return make_conninfo(**params)


def carregar_config() -> ConfigBanco:
    load_dotenv(override=False)
    port_raw = os.getenv("PGPORT", "5432")
    try:
        port = int(port_raw)
    except ValueError as exc:
        raise DadosInvalidos(f"PGPORT inválido: {port_raw!r}.") from exc

    return ConfigBanco(
        host=os.getenv("PGHOST", "localhost"),
        port=port,
        dbname=os.getenv("PGDATABASE", "peteats"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD") or None,
        sslmode=os.getenv("PGSSLMODE") or None,
    )


def obter_conninfo() -> str:
    return carregar_config().conninfo


@lru_cache(maxsize=64)
def carregar_sql(caminho_relativo: str) -> str:
    caminho = SQL_DIR / caminho_relativo
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo SQL não encontrado: {caminho}")
    return caminho.read_text(encoding="utf-8")


def traduzir_erro_banco(exc: errors.Error, *, remocao: bool = False) -> ErroDominio:
    constraint = (exc.diag.constraint_name or "").strip() if exc.diag else ""

    if isinstance(exc, errors.UniqueViolation):
        mensagem = MENSAGENS_CONSTRAINTS.get(
            constraint,
            "Já existe um registro com o mesmo valor único informado.",
        )
        return Duplicidade(mensagem)

    if isinstance(exc, errors.ForeignKeyViolation):
        if remocao:
            return ReferenciaInvalida(
                MENSAGENS_FK_REMOCAO.get(
                    constraint,
                    "Não é possível remover o registro pois há outros registros que dependem dele.",
                )
            )
        mensagem = MENSAGENS_CONSTRAINTS.get(
            constraint,
            "A operação viola uma referência de chave estrangeira.",
        )
        return ReferenciaInvalida(mensagem)

    if isinstance(exc, errors.CheckViolation):
        mensagem = MENSAGENS_CONSTRAINTS.get(
            constraint,
            "Os dados informados violam uma restrição de verificação do banco.",
        )
        return DadosInvalidos(mensagem)

    if isinstance(exc, errors.NotNullViolation):
        coluna = exc.diag.column_name if exc.diag else None
        if coluna:
            return DadosInvalidos(f"O campo obrigatório '{coluna}' não pode ser nulo.")
        return DadosInvalidos("Um campo obrigatório não foi informado.")

    if isinstance(exc, errors.DataError):
        return DadosInvalidos("Formato ou valor inválido para o tipo esperado pelo banco de dados.")

    return ErroDominio("Operação rejeitada pelas regras de integridade do banco de dados.")


@contextmanager
def abrir_conexao(conninfo: str | None = None) -> Iterator[Connection]:
    dsn = conninfo or obter_conninfo()
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        yield conn


@contextmanager
def tratar_erros_banco(*, remocao: bool = False) -> Iterator[None]:
    try:
        yield
    except (errors.IntegrityError, errors.DataError) as exc:
        raise traduzir_erro_banco(exc, remocao=remocao) from exc


def executar_script_sql(conn: Connection, caminho_relativo: str) -> None:
    script = carregar_sql(caminho_relativo)
    with tratar_erros_banco():
        conn.execute(script)
