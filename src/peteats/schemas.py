from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EspeciePet = Literal["Cao", "Gato"]
TipoPermissao = Literal["Principal", "Compartilhado", "Convidado"]
TipoAlimento = Literal["Racao", "Agua"]

MAC_REGEX = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def formatar_erros_validacao(erros: list[dict[str, Any]]) -> list[str]:
    mensagens: list[str] = []
    for erro in erros:
        loc = [str(p) for p in erro.get("loc", ()) if p not in ("body", "query", "path")]
        campo = ".".join(loc) if loc else "entrada"
        tipo = erro.get("type", "")
        msg = str(erro.get("msg", "Valor inválido."))

        if tipo == "missing":
            mensagens.append(f"Campo obrigatório ausente: '{campo}'.")
        elif tipo == "value_error":
            texto = msg.removeprefix("Value error, ").strip()
            mensagens.append(f"{campo}: {texto}")
        elif tipo == "literal_error":
            esperado = str(erro.get("ctx", {}).get("expected", "")).replace(" or ", " ou ")
            mensagens.append(f"Valor inválido para '{campo}'. Valores aceitos: {esperado}.")
        elif tipo in ("int_parsing", "int_type"):
            mensagens.append(f"O campo '{campo}' deve ser um número inteiro válido.")
        elif tipo in ("decimal_parsing", "decimal_type", "float_parsing"):
            mensagens.append(f"O campo '{campo}' deve ser um número decimal válido.")
        elif tipo == "date_from_datetime_parsing":
            mensagens.append(f"O campo '{campo}' deve ser uma data válida no formato AAAA-MM-DD.")
        elif tipo == "datetime_from_date_parsing":
            mensagens.append(f"O campo '{campo}' deve ser data e hora válidas em formato ISO-8601.")
        elif tipo == "greater_than":
            gt = erro.get("ctx", {}).get("gt")
            mensagens.append(f"O campo '{campo}' deve ser maior que {gt}.")
        elif tipo == "greater_than_equal":
            ge = erro.get("ctx", {}).get("ge")
            mensagens.append(f"O campo '{campo}' deve ser maior ou igual a {ge}.")
        elif tipo == "less_than":
            lt = erro.get("ctx", {}).get("lt")
            mensagens.append(f"O campo '{campo}' deve ser menor que {lt}.")
        elif tipo == "less_than_equal":
            le = erro.get("ctx", {}).get("le")
            mensagens.append(f"O campo '{campo}' deve ser menor ou igual a {le}.")
        elif tipo in ("date_parsing", "date_type", "date_from_datetime_inexact"):
            mensagens.append(f"O campo '{campo}' deve ser uma data válida no formato AAAA-MM-DD.")
        elif tipo in ("datetime_parsing", "datetime_type"):
            mensagens.append(f"O campo '{campo}' deve ser data e hora válidas em formato ISO-8601.")
        elif tipo == "string_too_short":
            min_len = erro.get("ctx", {}).get("min_length")
            mensagens.append(f"O campo '{campo}' deve ter no mínimo {min_len} caractere(s).")
        elif tipo == "string_too_long":
            max_len = erro.get("ctx", {}).get("max_length")
            mensagens.append(f"O campo '{campo}' deve ter no máximo {max_len} caractere(s).")
        elif tipo == "extra_forbidden":
            mensagens.append(f"Campo não permitido na requisição: '{campo}'.")
        else:
            mensagens.append(f"{campo}: {msg}")
    return mensagens


class ModeloBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


TAMANHO_PAGINA_PADRAO = 20
TAMANHO_PAGINA_MAXIMO = 100


class Paginacao(ModeloBase):

    pagina: int = Field(default=1, ge=1)
    tamanho: int = Field(default=TAMANHO_PAGINA_PADRAO, ge=1, le=TAMANHO_PAGINA_MAXIMO)

    @property
    def limite(self) -> int:
        return self.tamanho

    @property
    def deslocamento(self) -> int:
        return (self.pagina - 1) * self.tamanho


def _vazio_para_none(valor: str | None) -> str | None:
    return valor or None


class UsuarioFiltro(ModeloBase):
    nome: str | None = Field(default=None, max_length=120)
    email: str | None = Field(default=None, max_length=180)

    _normalizar = field_validator("nome", "email")(_vazio_para_none)


class UsuarioCreate(ModeloBase):
    nome: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=3, max_length=180)
    hash_senha: str = Field(..., min_length=4, max_length=255)
    telefone: str | None = Field(default=None, max_length=20)

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str) -> str:
        email = valor.lower()
        if not EMAIL_REGEX.match(email):
            raise ValueError("Informe um endereço de e-mail válido.")
        return email


class UsuarioUpdate(ModeloBase):
    nome: str | None = Field(default=None, min_length=1, max_length=120)
    email: str | None = Field(default=None, min_length=3, max_length=180)
    telefone: str | None = Field(default=None, max_length=20)

    @field_validator("email")
    @classmethod
    def validar_email(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        email = valor.lower()
        if not EMAIL_REGEX.match(email):
            raise ValueError("Informe um endereço de e-mail válido.")
        return email


class UsuarioOut(BaseModel):
    id_usuario: int
    nome: str
    email: str
    telefone: str | None
    data_criacao: datetime


class PetFiltro(ModeloBase):
    especie: EspeciePet | None = None
    nome: str | None = Field(default=None, max_length=100)

    _normalizar = field_validator("nome")(_vazio_para_none)


class PetCreate(ModeloBase):
    nome: str = Field(..., min_length=1, max_length=100)
    especie: EspeciePet
    raca: str | None = Field(default=None, max_length=80)
    data_nascimento: date | None = None
    peso_kg: Decimal | None = Field(default=None, gt=0)


class PetUpdate(ModeloBase):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    especie: EspeciePet | None = None
    raca: str | None = Field(default=None, max_length=80)
    data_nascimento: date | None = None
    peso_kg: Decimal | None = Field(default=None, gt=0)


class PetOut(BaseModel):
    id_pet: int
    nome: str
    especie: EspeciePet
    raca: str | None
    data_nascimento: date | None
    peso_kg: Decimal | None


class TutorPetCreate(ModeloBase):
    id_usuario: int = Field(..., ge=1)
    id_pet: int = Field(..., ge=1)
    tipo_permissao: TipoPermissao = "Principal"
    data_inicio: date = Field(default_factory=date.today)


class TutorPetOut(BaseModel):
    id_usuario: int
    id_pet: int
    tipo_permissao: TipoPermissao
    data_inicio: date


class DispositivoFiltro(ModeloBase):
    modelo: str | None = Field(default=None, max_length=80)
    firmware_versao: str | None = Field(default=None, max_length=40)

    _normalizar = field_validator("modelo", "firmware_versao")(_vazio_para_none)


class DispositivoCreate(ModeloBase):
    mac_address: str = Field(..., min_length=17, max_length=17)
    modelo: str = Field(..., min_length=1, max_length=80)
    firmware_versao: str = Field(..., min_length=1, max_length=40)
    data_ativacao: date = Field(default_factory=date.today)

    @field_validator("mac_address")
    @classmethod
    def validar_mac(cls, valor: str) -> str:
        mac = valor.upper()
        if not MAC_REGEX.match(mac):
            raise ValueError("O endereço MAC deve seguir o formato AA:BB:CC:DD:EE:FF.")
        return mac


class DispositivoUpdate(ModeloBase):
    modelo: str | None = Field(default=None, min_length=1, max_length=80)
    firmware_versao: str | None = Field(default=None, min_length=1, max_length=40)


class DispositivoOut(BaseModel):
    id_dispositivo: int
    mac_address: str
    modelo: str
    firmware_versao: str
    data_ativacao: date


class PlanoDietaCreate(ModeloBase):
    meta_comida_gramas: Decimal = Field(..., ge=0)
    meta_agua_ml: Decimal = Field(..., ge=0)
    data_vigencia: date = Field(default_factory=date.today)


class PlanoDietaOut(BaseModel):
    id_dieta: int
    id_pet: int
    meta_comida_gramas: Decimal
    meta_agua_ml: Decimal
    data_vigencia: date
    ativo: bool


class CadastroPetCompletoCreate(ModeloBase):
    id_usuario_tutor: int = Field(..., ge=1)
    tipo_permissao: TipoPermissao = "Principal"
    pet: PetCreate
    plano_dieta: PlanoDietaCreate


class CadastroPetCompletoOut(BaseModel):
    pet: PetOut
    tutor: TutorPetOut
    plano_dieta: PlanoDietaOut


class ConsumoFiltro(ModeloBase):
    id_pet: int | None = Field(default=None, ge=1)
    id_dispositivo: int | None = Field(default=None, ge=1)
    tipo_alimento: TipoAlimento | None = None


class RegistroConsumoCreate(ModeloBase):
    id_dispositivo: int = Field(..., ge=1)
    id_pet: int = Field(..., ge=1)
    tipo_alimento: TipoAlimento
    data_hora_inicio: datetime
    data_hora_fim: datetime
    quantidade_consumida_gramas: Decimal = Field(..., ge=0)

    @model_validator(mode="after")
    def validar_periodo(self) -> RegistroConsumoCreate:
        if self.data_hora_fim < self.data_hora_inicio:
            raise ValueError("A data/hora de término deve ser maior ou igual à data/hora de início.")
        return self


class RegistroConsumoOut(BaseModel):
    id_consumo: int
    id_dispositivo: int
    id_pet: int
    tipo_alimento: TipoAlimento
    data_hora_inicio: datetime
    data_hora_fim: datetime
    quantidade_consumida_gramas: Decimal


class ResumoPetOut(BaseModel):
    id_pet: int
    nome_pet: str
    especie: EspeciePet
    raca: str | None
    quantidade_eventos: int
    total_racao_consumida_gramas: Decimal
    total_agua_registrada: Decimal
    ultimo_consumo: datetime | None
    meta_diaria_racao_gramas: Decimal | None
    meta_diaria_agua_ml: Decimal | None
    tutores: str | None


class ConsumoPorPetRelatorioOut(BaseModel):
    id_pet: int
    nome_pet: str
    especie: EspeciePet
    total_eventos: int
    total_consumido_gramas: Decimal


class ComparativoMetaOut(BaseModel):
    id_pet: int
    nome_pet: str
    meta_comida_gramas: Decimal
    racao_registrada_gramas: Decimal
    diferenca_para_meta: Decimal


class ConsumoPorTipoOut(BaseModel):
    tipo_alimento: TipoAlimento
    numero_registros: int
    media_consumida: Decimal
    maior_consumo: Decimal
    menor_consumo: Decimal
