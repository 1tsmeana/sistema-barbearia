from dataclasses import dataclass
from datetime import date
import re


@dataclass
class Pessoa:
    nome: str
    email: str
    senha: str
    telefone: str = ""
    cpf: str = ""

    def validarEmail(self) -> bool:
        return bool(self.email and re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", self.email.strip()))

    def validarSenha(self) -> bool:
        return bool(self.senha and len(str(self.senha)) >= 3)


@dataclass
class Administrador(Pessoa):
    adminID: int | None = None


@dataclass
class Recepcionista(Pessoa):
    recepID: int | None = None


@dataclass
class Profissional(Pessoa):
    profID: int | None = None


@dataclass
class Cliente:
    nomeCliente: str
    telefoneCliente: str
    cpf: str = ""


@dataclass
class Servico:
    servID: int | None
    nomeServ: str
    descricao: str
    valor: float


@dataclass
class Agenda:
    servID: int
    descricao: str
    data: date | str
    horario: str = ""
    status: str = "Agendado"


@dataclass
class Atendimento:
    atendID: int | None
    status: str
    valorFinal: float
