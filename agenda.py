"""
agenda.py — Regras e dados dos compromissos (agendamentos).
"""
import os
from datetime import datetime

from tarefas import PASTA, carregar_json, chave_data_hora, data_valida, horario_valido, salvar_json

ARQ_AGENDA = os.path.join(PASTA, "agenda.json")


def carregar_agenda():
    return carregar_json(ARQ_AGENDA, [])


def salvar_agenda(agenda):
    salvar_json(ARQ_AGENDA, agenda)


def validar_compromisso(dados):
    """Devolve a mensagem de erro, ou None se estiver tudo certo."""
    if dados["titulo"] == "":
        return "Informe o título do compromisso."
    if not data_valida(dados["data"]):
        return "Data inválida. Use o formato dd/mm/aaaa."
    if not horario_valido(dados["horario"]):
        return "Horário inválido. Use o formato hh:mm."
    if chave_data_hora(dados) < datetime.now():
        return "A data e o horário do compromisso já passaram."
    return None


def buscar_conflito(agenda, data, horario):
    """Devolve o compromisso que já ocupa a mesma data e horário, se houver."""
    return next((c for c in agenda if c["data"] == data and c["horario"] == horario), None)


def buscar_compromisso(agenda, id_compromisso):
    return next((c for c in agenda if c["id"] == id_compromisso), None)


def adicionar_compromisso(agenda, dados):
    compromisso = {"id": max((c["id"] for c in agenda), default=0) + 1, **dados}
    agenda.append(compromisso)
    salvar_agenda(agenda)
    return compromisso


def excluir_compromisso(agenda, id_compromisso):
    agenda.remove(buscar_compromisso(agenda, id_compromisso))
    salvar_agenda(agenda)


def ordenar_agenda(agenda):
    return sorted(agenda, key=chave_data_hora)


def compromissos_futuros(agenda):
    agora = datetime.now()
    return [c for c in ordenar_agenda(agenda) if chave_data_hora(c) >= agora]


def ja_passou(compromisso):
    return chave_data_hora(compromisso) < datetime.now()
