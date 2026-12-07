"""
tarefas.py — Regras e dados das tarefas.

Aqui ficam as funções que não dependem da tela: ler e gravar o JSON,
validar campos, cadastrar, editar, concluir, excluir, filtrar e contar.
"""
import json
import os
from datetime import datetime

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_TAREFAS = os.path.join(PASTA, "tarefas.json")

PRIORIDADES = ["Alta", "Média", "Baixa"]
STATUS = ["Pendente", "Em andamento", "Concluída"]


# ---------------------------------------------------------------------------
# JSON
# ---------------------------------------------------------------------------
def carregar_json(caminho, padrao):
    """Lê um arquivo JSON. Se não existir ou estiver corrompido, devolve o padrão."""
    if not os.path.exists(caminho):
        return padrao
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (json.JSONDecodeError, OSError):
        return padrao


def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Data e horário
# ---------------------------------------------------------------------------
def data_valida(texto):
    """Devolve a data se estiver no formato dd/mm/aaaa e existir; senão None."""
    try:
        return datetime.strptime(texto, "%d/%m/%Y")
    except ValueError:
        return None


def horario_valido(texto):
    """Devolve o horário se estiver no formato hh:mm; senão None."""
    try:
        return datetime.strptime(texto, "%H:%M")
    except ValueError:
        return None


def chave_data_hora(item):
    """Usada para ordenar tarefas e compromissos por data e horário."""
    try:
        return datetime.strptime(f"{item['data']} {item['horario']}", "%d/%m/%Y %H:%M")
    except (ValueError, KeyError):
        return datetime.max


# ---------------------------------------------------------------------------
# Tarefas
# ---------------------------------------------------------------------------
def tarefas_de_exemplo():
    return [
        {"id": 1, "titulo": "Criar documentação", "descricao": "Documentar o módulo de relatórios.",
         "responsavel": "Ana", "prioridade": "Alta", "data": "28/12/2026", "horario": "14:30", "status": "Pendente"},
        {"id": 2, "titulo": "Reunião com equipe", "descricao": "Alinhar entregas da semana.",
         "responsavel": "Bruno", "prioridade": "Média", "data": "29/12/2026", "horario": "09:00", "status": "Em andamento"},
        {"id": 3, "titulo": "Enviar relatório", "descricao": "Relatório mensal para a diretoria.",
         "responsavel": "Carla", "prioridade": "Baixa", "data": "30/11/2026", "horario": "17:00", "status": "Concluída"},
    ]


def carregar_tarefas():
    tarefas = carregar_json(ARQ_TAREFAS, None)
    if tarefas is None:
        tarefas = tarefas_de_exemplo()
        salvar_tarefas(tarefas)
    return tarefas


def salvar_tarefas(tarefas):
    salvar_json(ARQ_TAREFAS, tarefas)


def validar_tarefa(dados):
    """Devolve a mensagem de erro, ou None se estiver tudo certo."""
    if dados["titulo"] == "":
        return "Informe o título da tarefa."
    if len(dados["titulo"]) > 80:
        return "O título deve ter no máximo 80 caracteres."
    if dados["prioridade"] not in PRIORIDADES:
        return "Selecione a prioridade (Alta, Média ou Baixa)."
    if not data_valida(dados["data"]):
        return "Data inválida. Use o formato dd/mm/aaaa, por exemplo 28/09/2026."
    if not horario_valido(dados["horario"]):
        return "Horário inválido. Use o formato hh:mm, por exemplo 14:30."
    if dados["status"] not in STATUS:
        return "Selecione um status válido."
    return None


def buscar_tarefa(tarefas, id_tarefa):
    return next((t for t in tarefas if t["id"] == id_tarefa), None)


def adicionar_tarefa(tarefas, dados):
    novo_id = max((t["id"] for t in tarefas), default=0) + 1
    tarefa = {"id": novo_id, **dados}
    tarefas.append(tarefa)
    salvar_tarefas(tarefas)
    return tarefa


def atualizar_tarefa(tarefas, id_tarefa, dados):
    tarefa = buscar_tarefa(tarefas, id_tarefa)
    tarefa.update(dados)
    salvar_tarefas(tarefas)
    return tarefa


def concluir_tarefa(tarefas, id_tarefa):
    tarefa = buscar_tarefa(tarefas, id_tarefa)
    tarefa["status"] = "Concluída"
    salvar_tarefas(tarefas)
    return tarefa


def excluir_tarefa(tarefas, id_tarefa):
    tarefas.remove(buscar_tarefa(tarefas, id_tarefa))
    salvar_tarefas(tarefas)


def remover_concluidas(tarefas):
    """Remove as concluídas da lista (no próprio objeto) e devolve quantas saíram."""
    antes = len(tarefas)
    tarefas[:] = [t for t in tarefas if t["status"] != "Concluída"]
    salvar_tarefas(tarefas)
    return antes - len(tarefas)


def filtrar_tarefas(tarefas, busca="", prioridade="Todas", status="Todos"):
    """Pesquisa por título/responsável e filtra por prioridade e status. Ordena por data."""
    busca = busca.strip().lower()
    resultado = []
    for t in sorted(tarefas, key=chave_data_hora):
        if busca and busca not in t["titulo"].lower() and busca not in t.get("responsavel", "").lower():
            continue
        if prioridade != "Todas" and t["prioridade"] != prioridade:
            continue
        if status != "Todos" and t["status"] != status:
            continue
        resultado.append(t)
    return resultado


def proximas_tarefas(tarefas, limite=8):
    """Abertas primeiro (por data), depois as concluídas."""
    abertas = sorted((t for t in tarefas if t["status"] != "Concluída"), key=chave_data_hora)
    concluidas = [t for t in tarefas if t["status"] == "Concluída"]
    return (abertas + concluidas)[:limite]


def contar_tarefas(tarefas):
    """Devolve (total, pendentes, concluídas). Pendente = tudo que não foi concluído."""
    total = len(tarefas)
    concluidas = sum(1 for t in tarefas if t["status"] == "Concluída")
    return total, total - concluidas, concluidas
