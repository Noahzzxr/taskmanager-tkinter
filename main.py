"""
TaskManager — Sistema Desktop de Tarefas e Agendamentos
Python + Tkinter

Telas: Início (dashboard), Tarefas, Agenda e Configurações.
Os dados ficam salvos em tarefas.json, agenda.json e config.json,
na mesma pasta deste arquivo.
"""
import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

# ---------------------------------------------------------------------------
# Arquivos de dados
# ---------------------------------------------------------------------------
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_TAREFAS = os.path.join(PASTA, "tarefas.json")
ARQ_AGENDA = os.path.join(PASTA, "agenda.json")
ARQ_CONFIG = os.path.join(PASTA, "config.json")

PRIORIDADES = ["Alta", "Média", "Baixa"]
STATUS = ["Pendente", "Em andamento", "Concluída"]

# ---------------------------------------------------------------------------
# Identidade visual: grafite + laranja sinalização
# ---------------------------------------------------------------------------
COR_MENU = "#1f2329"
COR_MENU_HOVER = "#2e343c"
COR_MENU_ATIVO = "#3a414b"
COR_TOPO = "#15181c"
COR_FUNDO = "#eceef1"
COR_CARTAO = "#ffffff"
COR_BORDA = "#d3d7dd"
COR_TEXTO = "#1f2329"
COR_SUAVE = "#68717d"
COR_DESTAQUE = "#f26b1d"
COR_DESTAQUE_ESCURO = "#c9530f"
COR_VERDE = "#2e8b57"
COR_VERMELHO = "#c0392b"
COR_AMARELO = "#d4a017"

FONTE = "Segoe UI"


# ---------------------------------------------------------------------------
# Funções de dados (JSON)
# ---------------------------------------------------------------------------
def carregar_json(caminho, padrao):
    if not os.path.exists(caminho):
        return padrao
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (json.JSONDecodeError, OSError):
        messagebox.showerror("Erro", f"Não foi possível ler {os.path.basename(caminho)}.\nO arquivo será recriado.")
        return padrao


def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)


def tarefas_de_exemplo():
    return [
        {"id": 1, "titulo": "Criar documentação", "descricao": "Documentar o módulo de relatórios.",
         "responsavel": "Ana", "prioridade": "Alta", "data": "28/12/2026", "horario": "14:30", "status": "Pendente"},
        {"id": 2, "titulo": "Reunião com equipe", "descricao": "Alinhar entregas da semana.",
         "responsavel": "Bruno", "prioridade": "Média", "data": "29/12/2026", "horario": "09:00", "status": "Em andamento"},
        {"id": 3, "titulo": "Enviar relatório", "descricao": "Relatório mensal para a diretoria.",
         "responsavel": "Carla", "prioridade": "Baixa", "data": "30/11/2026", "horario": "17:00", "status": "Concluída"},
    ]


# ---------------------------------------------------------------------------
# Validação
# ---------------------------------------------------------------------------
def data_valida(texto):
    try:
        return datetime.strptime(texto, "%d/%m/%Y")
    except ValueError:
        return None


def horario_valido(texto):
    try:
        return datetime.strptime(texto, "%H:%M")
    except ValueError:
        return None


def chave_data_hora(item):
    """Usada para ordenar por data e horário."""
    try:
        return datetime.strptime(f"{item['data']} {item['horario']}", "%d/%m/%Y %H:%M")
    except ValueError:
        return datetime.max


# ---------------------------------------------------------------------------
# Aplicação
# ---------------------------------------------------------------------------
class TaskManager:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("TaskManager — Tarefas e Agendamentos")
        self.janela.geometry("1240x720")
        self.janela.minsize(1180, 660)
        self.janela.resizable(True, True)  # redimensionamento controlado pelo minsize
        self.janela.configure(bg=COR_FUNDO)

        # Dados
        self.tarefas = carregar_json(ARQ_TAREFAS, None)
        if self.tarefas is None:
            self.tarefas = tarefas_de_exemplo()
            salvar_json(ARQ_TAREFAS, self.tarefas)
        self.agenda = carregar_json(ARQ_AGENDA, [])
        self.config = carregar_json(ARQ_CONFIG, {"usuario": "Usuário"})

        self.id_editando = None  # id da tarefa em edição (None = nova)

        # Indicadores do dashboard (variáveis)
        self.total_tarefas = tk.IntVar(value=0)
        self.total_pendentes = tk.IntVar(value=0)
        self.total_concluidas = tk.IntVar(value=0)
        self.total_compromissos = tk.IntVar(value=0)
        self.nome_usuario = tk.StringVar(value=self.config.get("usuario", "Usuário"))

        self.configurar_estilos()
        self.criar_topo()
        self.criar_menu()

        self.area = tk.Frame(self.janela, bg=COR_FUNDO)
        self.area.pack(side="left", fill="both", expand=True)

        self.telas = {
            "inicio": self.criar_tela_inicio(),
            "tarefas": self.criar_tela_tarefas(),
            "agenda": self.criar_tela_agenda(),
            "config": self.criar_tela_config(),
        }

        self.atualizar_tudo()
        self.mostrar_tela("inicio")

    # ------------------------------------------------------------------ estilo
    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Treeview", font=(FONTE, 10), rowheight=28, background=COR_CARTAO,
                         fieldbackground=COR_CARTAO, foreground=COR_TEXTO, borderwidth=0)
        estilo.configure("Treeview.Heading", font=(FONTE, 10, "bold"), background="#dfe3e8",
                         foreground=COR_TEXTO, relief="flat", padding=(6, 6))
        estilo.map("Treeview", background=[("selected", COR_DESTAQUE)], foreground=[("selected", "white")])
        estilo.map("Treeview.Heading", background=[("active", "#d0d5db")])
        estilo.configure("TCombobox", padding=5)

    def botao(self, pai, texto, comando, cor=COR_DESTAQUE, cor_hover=COR_DESTAQUE_ESCURO, cor_texto="white"):
        """Cria um botão padronizado com efeito ao passar o mouse."""
        b = tk.Button(pai, text=texto, command=comando, font=(FONTE, 10, "bold"),
                      bg=cor, fg=cor_texto, activebackground=cor_hover, activeforeground=cor_texto,
                      relief="flat", bd=0, padx=14, pady=7, cursor="hand2")
        b.bind("<Enter>", lambda e: b.configure(bg=cor_hover))
        b.bind("<Leave>", lambda e: b.configure(bg=cor))
        return b

    def rotulo(self, pai, texto, tamanho=10, negrito=False, cor=COR_TEXTO, bg=COR_CARTAO):
        return tk.Label(pai, text=texto, font=(FONTE, tamanho, "bold" if negrito else "normal"),
                        fg=cor, bg=bg, anchor="w")

    def cartao(self, pai):
        return tk.Frame(pai, bg=COR_CARTAO, highlightbackground=COR_BORDA, highlightthickness=1)

    # ------------------------------------------------------------------ topo
    def criar_topo(self):
        topo = tk.Frame(self.janela, bg=COR_TOPO, height=52)
        topo.pack(side="top", fill="x")
        topo.pack_propagate(False)

        marca = tk.Label(topo, text="TASK", font=(FONTE, 15, "bold"), fg="white", bg=COR_TOPO)
        marca.pack(side="left", padx=(20, 0))
        tk.Label(topo, text="MANAGER", font=(FONTE, 15, "bold"), fg=COR_DESTAQUE, bg=COR_TOPO).pack(side="left")

        tk.Label(topo, textvariable=self.nome_usuario, font=(FONTE, 10), fg="white", bg=COR_TOPO).pack(side="right", padx=(0, 20))
        tk.Label(topo, text="●", font=(FONTE, 10), fg=COR_VERDE, bg=COR_TOPO).pack(side="right", padx=(0, 6))

        # faixa laranja embaixo do topo (posicionada com place)
        faixa = tk.Frame(self.janela, bg=COR_DESTAQUE, height=3)
        faixa.place(x=0, y=52, relwidth=1)

    # ------------------------------------------------------------------ menu
    def criar_menu(self):
        self.menu = tk.Frame(self.janela, bg=COR_MENU, width=210)
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        tk.Label(self.menu, text="NAVEGAÇÃO", font=(FONTE, 8, "bold"), fg=COR_SUAVE, bg=COR_MENU).pack(anchor="w", padx=22, pady=(24, 8))

        self.botoes_menu = {}
        opcoes = [("inicio", "⌂   Início"), ("tarefas", "☰   Tarefas"),
                  ("agenda", "▦   Agenda"), ("config", "⚙   Configurações")]
        for chave, texto in opcoes:
            b = tk.Button(self.menu, text=texto, anchor="w", font=(FONTE, 11), fg="#d7dbe0", bg=COR_MENU,
                          activebackground=COR_MENU_ATIVO, activeforeground="white", relief="flat", bd=0,
                          padx=22, pady=11, cursor="hand2", command=lambda c=chave: self.mostrar_tela(c))
            b.pack(fill="x")
            b.bind("<Enter>", lambda e, c=chave: self.hover_menu(c, True))
            b.bind("<Leave>", lambda e, c=chave: self.hover_menu(c, False))
            self.botoes_menu[chave] = b

        tk.Label(self.menu, text="v1.0 · Python + Tkinter", font=(FONTE, 8), fg=COR_SUAVE, bg=COR_MENU).pack(side="bottom", pady=14)

    def hover_menu(self, chave, entrando):
        if chave == self.tela_atual:
            return
        self.botoes_menu[chave].configure(bg=COR_MENU_HOVER if entrando else COR_MENU)

    def mostrar_tela(self, chave):
        self.tela_atual = chave
        for nome, tela in self.telas.items():
            tela.pack_forget()
            self.botoes_menu[nome].configure(bg=COR_MENU, fg="#d7dbe0", font=(FONTE, 11))
        self.telas[chave].pack(fill="both", expand=True, padx=24, pady=(24, 20))
        self.botoes_menu[chave].configure(bg=COR_MENU_ATIVO, fg=COR_DESTAQUE, font=(FONTE, 11, "bold"))
        self.atualizar_tudo()

    # ================================================================== INÍCIO
    def criar_tela_inicio(self):
        tela = tk.Frame(self.area, bg=COR_FUNDO)
        self.rotulo(tela, "Dashboard", 18, True, bg=COR_FUNDO).pack(anchor="w")
        self.rotulo(tela, "Resumo das tarefas e compromissos", 10, cor=COR_SUAVE, bg=COR_FUNDO).pack(anchor="w", pady=(0, 16))

        linha = tk.Frame(tela, bg=COR_FUNDO)
        linha.pack(fill="x")
        indicadores = [
            (self.total_tarefas, "Tarefas", COR_TEXTO),
            (self.total_pendentes, "Pendentes", COR_AMARELO),
            (self.total_concluidas, "Concluídas", COR_VERDE),
            (self.total_compromissos, "Compromissos futuros", COR_DESTAQUE),
        ]
        for coluna, (variavel, titulo, cor) in enumerate(indicadores):
            c = self.cartao(linha)
            c.grid(row=0, column=coluna, sticky="nsew", padx=(0 if coluna == 0 else 12, 0))
            linha.columnconfigure(coluna, weight=1)
            tk.Frame(c, bg=cor, width=5).place(x=0, y=0, relheight=1)  # barra colorida
            tk.Label(c, textvariable=variavel, font=(FONTE, 28, "bold"), fg=cor, bg=COR_CARTAO).pack(anchor="w", padx=22, pady=(14, 0))
            self.rotulo(c, titulo, 10, cor=COR_SUAVE).pack(anchor="w", padx=22, pady=(0, 14))

        baixo = tk.Frame(tela, bg=COR_FUNDO)
        baixo.pack(fill="both", expand=True, pady=(20, 0))
        baixo.columnconfigure(0, weight=3)
        baixo.columnconfigure(1, weight=2)
        baixo.rowconfigure(0, weight=1)

        # Próximas tarefas
        c1 = self.cartao(baixo)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.rotulo(c1, "Próximas tarefas", 12, True).pack(anchor="w", padx=16, pady=(14, 8))
        self.lista_proximas = ttk.Treeview(c1, columns=("st", "tarefa", "prioridade", "quando"), show="headings", height=8)
        for col, titulo, larg in [("st", "", 40), ("tarefa", "Tarefa", 220), ("prioridade", "Prioridade", 90), ("quando", "Data / hora", 130)]:
            self.lista_proximas.heading(col, text=titulo)
            self.lista_proximas.column(col, width=larg, anchor="center" if col != "tarefa" else "w", stretch=col == "tarefa")
        self.configurar_tags(self.lista_proximas)
        self.lista_proximas.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # Próximos agendamentos
        c2 = self.cartao(baixo)
        c2.grid(row=0, column=1, sticky="nsew")
        self.rotulo(c2, "Próximos agendamentos", 12, True).pack(anchor="w", padx=16, pady=(14, 8))
        self.texto_agenda_inicio = tk.Label(c2, text="", justify="left", anchor="nw", font=("Consolas", 10),
                                            fg=COR_TEXTO, bg=COR_CARTAO)
        self.texto_agenda_inicio.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        return tela

    # ================================================================= TAREFAS
    def criar_tela_tarefas(self):
        tela = tk.Frame(self.area, bg=COR_FUNDO)
        tela.columnconfigure(1, weight=1)
        tela.rowconfigure(1, weight=1)

        self.rotulo(tela, "Tarefas", 18, True, bg=COR_FUNDO).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        # ---------- formulário
        form = self.cartao(tela)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        self.titulo_form = self.rotulo(form, "Nova tarefa", 12, True)
        self.titulo_form.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 6))

        def campo(linha, texto):
            self.rotulo(form, texto, 9, True, COR_SUAVE).grid(row=linha, column=0, columnspan=2, sticky="w", padx=16, pady=(6, 2))

        campo(1, "Título *")
        self.ent_titulo = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=30)
        self.ent_titulo.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, ipady=4)

        campo(3, "Descrição")
        self.txt_descricao = tk.Text(form, font=(FONTE, 10), relief="solid", bd=1, width=30, height=3, wrap="word")
        self.txt_descricao.grid(row=4, column=0, columnspan=2, sticky="ew", padx=16)

        campo(5, "Responsável")
        self.ent_responsavel = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1)
        self.ent_responsavel.grid(row=6, column=0, columnspan=2, sticky="ew", padx=16, ipady=4)

        self.rotulo(form, "Prioridade *", 9, True, COR_SUAVE).grid(row=7, column=0, sticky="w", padx=(16, 4), pady=(6, 2))
        self.rotulo(form, "Status", 9, True, COR_SUAVE).grid(row=7, column=1, sticky="w", padx=(4, 16), pady=(6, 2))
        self.cmb_prioridade = ttk.Combobox(form, values=PRIORIDADES, state="readonly", width=14, font=(FONTE, 10))
        self.cmb_prioridade.grid(row=8, column=0, sticky="ew", padx=(16, 4))
        self.cmb_status = ttk.Combobox(form, values=STATUS, state="readonly", width=14, font=(FONTE, 10))
        self.cmb_status.grid(row=8, column=1, sticky="ew", padx=(4, 16))
        self.cmb_status.bind("<<ComboboxSelected>>", self.status_mudou)

        self.rotulo(form, "Data * (dd/mm/aaaa)", 9, True, COR_SUAVE).grid(row=9, column=0, sticky="w", padx=(16, 4), pady=(6, 2))
        self.rotulo(form, "Horário * (hh:mm)", 9, True, COR_SUAVE).grid(row=9, column=1, sticky="w", padx=(4, 16), pady=(6, 2))
        self.ent_data = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=14)
        self.ent_data.grid(row=10, column=0, sticky="ew", padx=(16, 4), ipady=4)
        self.ent_horario = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=14)
        self.ent_horario.grid(row=10, column=1, sticky="ew", padx=(4, 16), ipady=4)

        self.var_concluida = tk.BooleanVar(value=False)
        tk.Checkbutton(form, text="Tarefa concluída", variable=self.var_concluida, command=self.check_mudou,
                       font=(FONTE, 10), bg=COR_CARTAO, activebackground=COR_CARTAO, cursor="hand2"
                       ).grid(row=11, column=0, columnspan=2, sticky="w", padx=12, pady=(10, 0))

        botoes = tk.Frame(form, bg=COR_CARTAO)
        botoes.grid(row=12, column=0, columnspan=2, sticky="ew", padx=16, pady=(12, 16))
        self.btn_salvar = self.botao(botoes, "SALVAR TAREFA", self.salvar_tarefa)
        self.btn_salvar.pack(side="left")
        self.botao(botoes, "Limpar", self.limpar_formulario_tarefa, "#e1e4e8", "#cfd4da", COR_TEXTO).pack(side="left", padx=8)

        self.limpar_formulario_tarefa()

        # ---------- lista
        lista = self.cartao(tela)
        lista.grid(row=1, column=1, sticky="nsew")

        filtros = tk.Frame(lista, bg=COR_CARTAO)
        filtros.pack(fill="x", padx=16, pady=(14, 8))
        self.rotulo(filtros, "Pesquisar", 9, True, COR_SUAVE).pack(side="left")
        self.var_busca = tk.StringVar()
        self.var_busca.trace_add("write", lambda *a: self.atualizar_lista_tarefas())
        tk.Entry(filtros, textvariable=self.var_busca, font=(FONTE, 10), relief="solid", bd=1, width=16).pack(side="left", padx=(6, 14), ipady=3)

        self.rotulo(filtros, "Prioridade", 9, True, COR_SUAVE).pack(side="left")
        self.filtro_prioridade = ttk.Combobox(filtros, values=["Todas"] + PRIORIDADES, state="readonly", width=8)
        self.filtro_prioridade.set("Todas")
        self.filtro_prioridade.pack(side="left", padx=(6, 14))
        self.filtro_prioridade.bind("<<ComboboxSelected>>", lambda e: self.atualizar_lista_tarefas())

        self.rotulo(filtros, "Status", 9, True, COR_SUAVE).pack(side="left")
        self.filtro_status = ttk.Combobox(filtros, values=["Todos"] + STATUS, state="readonly", width=12)
        self.filtro_status.set("Todos")
        self.filtro_status.pack(side="left", padx=(6, 0))
        self.filtro_status.bind("<<ComboboxSelected>>", lambda e: self.atualizar_lista_tarefas())

        acoes = tk.Frame(lista, bg=COR_CARTAO)
        acoes.pack(fill="x", padx=16, pady=(0, 10))
        self.botao(acoes, "+ Nova tarefa", self.nova_tarefa).pack(side="left")
        self.botao(acoes, "✎ Editar", self.editar_tarefa, "#3d6fb6", "#2f5994").pack(side="left", padx=(8, 0))
        self.botao(acoes, "✓ Concluir", self.concluir_tarefa, COR_VERDE, "#236b43").pack(side="left", padx=(8, 0))
        self.botao(acoes, "✕ Excluir", self.excluir_tarefa, COR_VERMELHO, "#992d22").pack(side="left", padx=(8, 0))

        quadro = tk.Frame(lista, bg=COR_CARTAO)
        quadro.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        colunas = ("id", "tarefa", "responsavel", "prioridade", "data", "horario", "status")
        self.tree_tarefas = ttk.Treeview(quadro, columns=colunas, show="headings", selectmode="browse")
        larguras = {"id": 36, "tarefa": 170, "responsavel": 95, "prioridade": 86, "data": 82, "horario": 66, "status": 100}
        titulos = {"id": "ID", "tarefa": "Tarefa", "responsavel": "Responsável", "prioridade": "Prioridade",
                   "data": "Data", "horario": "Horário", "status": "Status"}
        for col in colunas:
            self.tree_tarefas.heading(col, text=titulos[col])
            self.tree_tarefas.column(col, width=larguras[col], minwidth=larguras[col],
                                     anchor="w" if col in ("tarefa", "responsavel") else "center",
                                     stretch=col == "tarefa")
        self.configurar_tags(self.tree_tarefas)
        barra = ttk.Scrollbar(quadro, orient="vertical", command=self.tree_tarefas.yview)
        self.tree_tarefas.configure(yscrollcommand=barra.set)
        self.tree_tarefas.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.tree_tarefas.bind("<Double-1>", lambda e: self.editar_tarefa())
        self.tree_tarefas.bind("<Delete>", lambda e: self.excluir_tarefa())
        return tela

    def configurar_tags(self, tree):
        tree.tag_configure("Alta", foreground=COR_VERMELHO)
        tree.tag_configure("Média", foreground="#9a6b00")
        tree.tag_configure("Baixa", foreground=COR_TEXTO)
        tree.tag_configure("Concluída", foreground="#8a929c")

    # ---------- eventos do formulário
    def status_mudou(self, evento=None):
        self.var_concluida.set(self.cmb_status.get() == "Concluída")

    def check_mudou(self):
        if self.var_concluida.get():
            self.cmb_status.set("Concluída")
        elif self.cmb_status.get() == "Concluída":
            self.cmb_status.set("Pendente")

    def limpar_formulario_tarefa(self):
        self.id_editando = None
        self.titulo_form.configure(text="Nova tarefa")
        self.btn_salvar.configure(text="SALVAR TAREFA")
        self.ent_titulo.delete(0, tk.END)
        self.txt_descricao.delete("1.0", tk.END)
        self.ent_responsavel.delete(0, tk.END)
        self.ent_responsavel.insert(0, self.nome_usuario.get())
        self.cmb_prioridade.set("")
        self.cmb_status.set("Pendente")
        self.ent_data.delete(0, tk.END)
        self.ent_data.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.ent_horario.delete(0, tk.END)
        self.var_concluida.set(False)

    def nova_tarefa(self):
        self.limpar_formulario_tarefa()
        self.tree_tarefas.selection_remove(self.tree_tarefas.selection())
        self.ent_titulo.focus_set()

    def tarefa_selecionada(self):
        selecao = self.tree_tarefas.selection()
        if not selecao:
            messagebox.showinfo("Atenção", "Selecione uma tarefa na lista.")
            return None
        id_tarefa = int(self.tree_tarefas.item(selecao[0], "values")[0])
        return next((t for t in self.tarefas if t["id"] == id_tarefa), None)

    def salvar_tarefa(self):
        titulo = self.ent_titulo.get().strip()
        descricao = self.txt_descricao.get("1.0", tk.END).strip()
        responsavel = self.ent_responsavel.get().strip()
        prioridade = self.cmb_prioridade.get()
        data = self.ent_data.get().strip()
        horario = self.ent_horario.get().strip()
        status = self.cmb_status.get() or "Pendente"

        # Validação
        if titulo == "":
            messagebox.showwarning("Atenção", "Informe o título da tarefa.")
            self.ent_titulo.focus_set()
            return
        if len(titulo) > 80:
            messagebox.showwarning("Atenção", "O título deve ter no máximo 80 caracteres.")
            return
        if prioridade not in PRIORIDADES:
            messagebox.showwarning("Atenção", "Selecione a prioridade (Alta, Média ou Baixa).")
            self.cmb_prioridade.focus_set()
            return
        if not data_valida(data):
            messagebox.showwarning("Atenção", "Data inválida. Use o formato dd/mm/aaaa, por exemplo 28/09/2026.")
            self.ent_data.focus_set()
            return
        if not horario_valido(horario):
            messagebox.showwarning("Atenção", "Horário inválido. Use o formato hh:mm, por exemplo 14:30.")
            self.ent_horario.focus_set()
            return

        dados = {"titulo": titulo, "descricao": descricao, "responsavel": responsavel,
                 "prioridade": prioridade, "data": data, "horario": horario, "status": status}

        if self.id_editando is None:
            novo_id = max((t["id"] for t in self.tarefas), default=0) + 1
            self.tarefas.append({"id": novo_id, **dados})
            mensagem = "Tarefa cadastrada com sucesso!"
        else:
            tarefa = next(t for t in self.tarefas if t["id"] == self.id_editando)
            tarefa.update(dados)
            mensagem = "Tarefa atualizada com sucesso!"

        salvar_json(ARQ_TAREFAS, self.tarefas)
        self.limpar_formulario_tarefa()
        self.atualizar_tudo()
        messagebox.showinfo("TaskManager", mensagem)

    def editar_tarefa(self):
        tarefa = self.tarefa_selecionada()
        if not tarefa:
            return
        self.limpar_formulario_tarefa()
        self.id_editando = tarefa["id"]
        self.titulo_form.configure(text=f"Editando tarefa #{tarefa['id']:02d}")
        self.btn_salvar.configure(text="SALVAR ALTERAÇÕES")
        self.ent_titulo.insert(0, tarefa["titulo"])
        self.txt_descricao.insert("1.0", tarefa.get("descricao", ""))
        self.ent_responsavel.delete(0, tk.END)
        self.ent_responsavel.insert(0, tarefa.get("responsavel", ""))
        self.cmb_prioridade.set(tarefa["prioridade"])
        self.cmb_status.set(tarefa["status"])
        self.ent_data.delete(0, tk.END)
        self.ent_data.insert(0, tarefa["data"])
        self.ent_horario.insert(0, tarefa["horario"])
        self.var_concluida.set(tarefa["status"] == "Concluída")
        self.ent_titulo.focus_set()

    def concluir_tarefa(self):
        tarefa = self.tarefa_selecionada()
        if not tarefa:
            return
        if tarefa["status"] == "Concluída":
            messagebox.showinfo("TaskManager", "Esta tarefa já está concluída.")
            return
        tarefa["status"] = "Concluída"
        salvar_json(ARQ_TAREFAS, self.tarefas)
        if self.id_editando == tarefa["id"]:
            self.limpar_formulario_tarefa()
        self.atualizar_tudo()
        messagebox.showinfo("TaskManager", f"Tarefa \"{tarefa['titulo']}\" concluída!")

    def excluir_tarefa(self):
        tarefa = self.tarefa_selecionada()
        if not tarefa:
            return
        if not messagebox.askyesno("Excluir tarefa", f"Deseja excluir a tarefa \"{tarefa['titulo']}\"?"):
            return
        self.tarefas.remove(tarefa)
        salvar_json(ARQ_TAREFAS, self.tarefas)
        if self.id_editando == tarefa["id"]:
            self.limpar_formulario_tarefa()
        self.atualizar_tudo()

    def atualizar_lista_tarefas(self):
        busca = self.var_busca.get().strip().lower()
        prioridade = self.filtro_prioridade.get()
        status = self.filtro_status.get()

        self.tree_tarefas.delete(*self.tree_tarefas.get_children())
        for t in sorted(self.tarefas, key=chave_data_hora):
            if busca and busca not in t["titulo"].lower() and busca not in t.get("responsavel", "").lower():
                continue
            if prioridade != "Todas" and t["prioridade"] != prioridade:
                continue
            if status != "Todos" and t["status"] != status:
                continue
            tag = "Concluída" if t["status"] == "Concluída" else t["prioridade"]
            self.tree_tarefas.insert("", tk.END, tags=(tag,), values=(
                f"{t['id']:02d}", t["titulo"], t.get("responsavel", ""), t["prioridade"],
                t["data"], t["horario"], t["status"]))

    # ================================================================== AGENDA
    def criar_tela_agenda(self):
        tela = tk.Frame(self.area, bg=COR_FUNDO)
        tela.columnconfigure(1, weight=1)
        tela.rowconfigure(1, weight=1)
        self.rotulo(tela, "Agenda", 18, True, bg=COR_FUNDO).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        form = self.cartao(tela)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        self.rotulo(form, "Novo compromisso", 12, True).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 6))

        self.rotulo(form, "Título do compromisso *", 9, True, COR_SUAVE).grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(6, 2))
        self.ag_titulo = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=34)
        self.ag_titulo.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, ipady=4)

        self.rotulo(form, "Data * (dd/mm/aaaa)", 9, True, COR_SUAVE).grid(row=3, column=0, sticky="w", padx=(16, 4), pady=(6, 2))
        self.rotulo(form, "Horário * (hh:mm)", 9, True, COR_SUAVE).grid(row=3, column=1, sticky="w", padx=(4, 16), pady=(6, 2))
        self.ag_data = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=14)
        self.ag_data.grid(row=4, column=0, sticky="ew", padx=(16, 4), ipady=4)
        self.ag_horario = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1, width=14)
        self.ag_horario.grid(row=4, column=1, sticky="ew", padx=(4, 16), ipady=4)

        self.rotulo(form, "Local", 9, True, COR_SUAVE).grid(row=5, column=0, columnspan=2, sticky="w", padx=16, pady=(6, 2))
        self.ag_local = tk.Entry(form, font=(FONTE, 10), relief="solid", bd=1)
        self.ag_local.grid(row=6, column=0, columnspan=2, sticky="ew", padx=16, ipady=4)

        self.rotulo(form, "Descrição", 9, True, COR_SUAVE).grid(row=7, column=0, columnspan=2, sticky="w", padx=16, pady=(6, 2))
        self.ag_descricao = tk.Text(form, font=(FONTE, 10), relief="solid", bd=1, width=34, height=4, wrap="word")
        self.ag_descricao.grid(row=8, column=0, columnspan=2, sticky="ew", padx=16)

        botoes = tk.Frame(form, bg=COR_CARTAO)
        botoes.grid(row=9, column=0, columnspan=2, sticky="ew", padx=16, pady=(14, 16))
        self.botao(botoes, "AGENDAR", self.agendar).pack(side="left")
        self.botao(botoes, "Limpar", self.limpar_formulario_agenda, "#e1e4e8", "#cfd4da", COR_TEXTO).pack(side="left", padx=8)
        self.limpar_formulario_agenda()

        lista = self.cartao(tela)
        lista.grid(row=1, column=1, sticky="nsew")
        topo_lista = tk.Frame(lista, bg=COR_CARTAO)
        topo_lista.pack(fill="x", padx=16, pady=(14, 8))
        self.rotulo(topo_lista, "Próximos agendamentos", 12, True).pack(side="left")
        self.botao(topo_lista, "✕ Excluir", self.excluir_compromisso, COR_VERMELHO, "#992d22").pack(side="right")
        self.var_mostrar_passados = tk.BooleanVar(value=False)
        tk.Checkbutton(topo_lista, text="Mostrar passados", variable=self.var_mostrar_passados,
                       command=self.atualizar_lista_agenda, bg=COR_CARTAO, activebackground=COR_CARTAO,
                       font=(FONTE, 9)).pack(side="right", padx=10)

        colunas = ("data", "horario", "titulo", "local")
        self.tree_agenda = ttk.Treeview(lista, columns=colunas, show="headings", selectmode="browse")
        for col, titulo, larg in [("data", "Data", 70), ("horario", "Horário", 70), ("titulo", "Compromisso", 230), ("local", "Local", 160)]:
            self.tree_agenda.heading(col, text=titulo)
            self.tree_agenda.column(col, width=larg, anchor="center" if col in ("data", "horario") else "w",
                                    stretch=col in ("titulo", "local"))
        self.tree_agenda.tag_configure("passado", foreground="#8a929c")
        self.tree_agenda.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.tree_agenda.bind("<<TreeviewSelect>>", self.mostrar_detalhe_compromisso)

        self.detalhe_agenda = tk.Label(lista, text="Selecione um compromisso para ver a descrição.", justify="left",
                                       anchor="w", wraplength=520, font=(FONTE, 9), fg=COR_SUAVE, bg=COR_CARTAO)
        self.detalhe_agenda.pack(fill="x", padx=16, pady=(0, 14))
        return tela

    def limpar_formulario_agenda(self):
        for entrada in (self.ag_titulo, self.ag_data, self.ag_horario, self.ag_local):
            entrada.delete(0, tk.END)
        self.ag_descricao.delete("1.0", tk.END)
        self.ag_data.insert(0, datetime.now().strftime("%d/%m/%Y"))

    def agendar(self):
        titulo = self.ag_titulo.get().strip()
        data = self.ag_data.get().strip()
        horario = self.ag_horario.get().strip()
        local = self.ag_local.get().strip()
        descricao = self.ag_descricao.get("1.0", tk.END).strip()

        if titulo == "":
            messagebox.showwarning("Atenção", "Informe o título do compromisso.")
            self.ag_titulo.focus_set()
            return
        if not data_valida(data):
            messagebox.showwarning("Atenção", "Data inválida. Use o formato dd/mm/aaaa.")
            self.ag_data.focus_set()
            return
        if not horario_valido(horario):
            messagebox.showwarning("Atenção", "Horário inválido. Use o formato hh:mm.")
            self.ag_horario.focus_set()
            return
        compromisso = {"titulo": titulo, "data": data, "horario": horario, "local": local, "descricao": descricao}
        if chave_data_hora(compromisso) < datetime.now():
            messagebox.showwarning("Atenção", "A data e o horário do compromisso já passaram.")
            return
        conflito = next((c for c in self.agenda if c["data"] == data and c["horario"] == horario), None)
        if conflito and not messagebox.askyesno("Conflito de horário",
                                                f"Já existe \"{conflito['titulo']}\" em {data} às {horario}.\nAgendar mesmo assim?"):
            return

        compromisso["id"] = max((c["id"] for c in self.agenda), default=0) + 1
        self.agenda.append(compromisso)
        salvar_json(ARQ_AGENDA, self.agenda)
        self.limpar_formulario_agenda()
        self.atualizar_tudo()
        messagebox.showinfo("TaskManager", "Compromisso agendado!")

    def excluir_compromisso(self):
        selecao = self.tree_agenda.selection()
        if not selecao:
            messagebox.showinfo("Atenção", "Selecione um compromisso na lista.")
            return
        id_comp = int(selecao[0])
        compromisso = next(c for c in self.agenda if c["id"] == id_comp)
        if messagebox.askyesno("Excluir compromisso", f"Excluir \"{compromisso['titulo']}\"?"):
            self.agenda.remove(compromisso)
            salvar_json(ARQ_AGENDA, self.agenda)
            self.atualizar_tudo()

    def mostrar_detalhe_compromisso(self, evento=None):
        selecao = self.tree_agenda.selection()
        if not selecao:
            return
        c = next((c for c in self.agenda if c["id"] == int(selecao[0])), None)
        if c:
            texto = f"{c['titulo']} — {c['data']} às {c['horario']}"
            if c.get("local"):
                texto += f" · {c['local']}"
            texto += f"\n{c.get('descricao') or 'Sem descrição.'}"
            self.detalhe_agenda.configure(text=texto, fg=COR_TEXTO)

    def compromissos_futuros(self):
        agora = datetime.now()
        return sorted((c for c in self.agenda if chave_data_hora(c) >= agora), key=chave_data_hora)

    def atualizar_lista_agenda(self):
        self.tree_agenda.delete(*self.tree_agenda.get_children())
        agora = datetime.now()
        itens = sorted(self.agenda, key=chave_data_hora)
        for c in itens:
            passado = chave_data_hora(c) < agora
            if passado and not self.var_mostrar_passados.get():
                continue
            self.tree_agenda.insert("", tk.END, iid=str(c["id"]), tags=("passado",) if passado else (),
                                    values=(c["data"][:5], c["horario"], c["titulo"], c.get("local", "")))
        self.detalhe_agenda.configure(text="Selecione um compromisso para ver a descrição.", fg=COR_SUAVE)

    # =========================================================== CONFIGURAÇÕES
    def criar_tela_config(self):
        tela = tk.Frame(self.area, bg=COR_FUNDO)
        self.rotulo(tela, "Configurações", 18, True, bg=COR_FUNDO).pack(anchor="w", pady=(0, 12))

        c = self.cartao(tela)
        c.pack(anchor="w", fill="x")
        self.rotulo(c, "Nome do usuário", 9, True, COR_SUAVE).pack(anchor="w", padx=16, pady=(16, 2))
        self.ent_usuario = tk.Entry(c, font=(FONTE, 10), relief="solid", bd=1, width=40)
        self.ent_usuario.insert(0, self.nome_usuario.get())
        self.ent_usuario.pack(anchor="w", padx=16, ipady=4)
        self.botao(c, "Salvar configurações", self.salvar_config).pack(anchor="w", padx=16, pady=14)

        c2 = self.cartao(tela)
        c2.pack(anchor="w", fill="x", pady=(16, 0))
        self.rotulo(c2, "Dados", 12, True).pack(anchor="w", padx=16, pady=(14, 4))
        self.rotulo(c2, f"Arquivos salvos em: {PASTA}", 9, cor=COR_SUAVE).pack(anchor="w", padx=16)
        self.botao(c2, "Apagar tarefas concluídas", self.apagar_concluidas, COR_VERMELHO, "#992d22").pack(anchor="w", padx=16, pady=14)
        return tela

    def salvar_config(self):
        nome = self.ent_usuario.get().strip()
        if nome == "":
            messagebox.showwarning("Atenção", "Informe o nome do usuário.")
            return
        self.nome_usuario.set(nome)
        self.config["usuario"] = nome
        salvar_json(ARQ_CONFIG, self.config)
        messagebox.showinfo("TaskManager", "Configurações salvas.")

    def apagar_concluidas(self):
        concluidas = [t for t in self.tarefas if t["status"] == "Concluída"]
        if not concluidas:
            messagebox.showinfo("TaskManager", "Não há tarefas concluídas.")
            return
        if messagebox.askyesno("Confirmar", f"Apagar {len(concluidas)} tarefa(s) concluída(s)?"):
            self.tarefas = [t for t in self.tarefas if t["status"] != "Concluída"]
            salvar_json(ARQ_TAREFAS, self.tarefas)
            self.atualizar_tudo()

    # ====================================================== CONTADOR AUTOMÁTICO
    def atualizar_indicadores(self):
        total = len(self.tarefas)
        concluidas = sum(1 for t in self.tarefas if t["status"] == "Concluída")
        self.total_tarefas.set(total)
        self.total_concluidas.set(concluidas)
        self.total_pendentes.set(total - concluidas)
        self.total_compromissos.set(len(self.compromissos_futuros()))

    def atualizar_inicio(self):
        self.lista_proximas.delete(*self.lista_proximas.get_children())
        abertas = sorted((t for t in self.tarefas if t["status"] != "Concluída"), key=chave_data_hora)
        concluidas = [t for t in self.tarefas if t["status"] == "Concluída"]
        for t in (abertas + concluidas)[:8]:
            simbolo = "☑" if t["status"] == "Concluída" else ("◐" if t["status"] == "Em andamento" else "☐")
            tag = "Concluída" if t["status"] == "Concluída" else t["prioridade"]
            self.lista_proximas.insert("", tk.END, tags=(tag,),
                                       values=(simbolo, t["titulo"], t["prioridade"], f"{t['data']} {t['horario']}"))

        futuros = self.compromissos_futuros()[:8]
        if futuros:
            linhas = [f"{c['data'][:5]}  {c['horario']}  {c['titulo']}" for c in futuros]
            self.texto_agenda_inicio.configure(text="\n\n".join(linhas), fg=COR_TEXTO)
        else:
            self.texto_agenda_inicio.configure(text="Nenhum compromisso futuro.\nCadastre na tela Agenda.", fg=COR_SUAVE)

    def atualizar_tudo(self):
        self.atualizar_indicadores()
        self.atualizar_inicio()
        self.atualizar_lista_tarefas()
        self.atualizar_lista_agenda()


if __name__ == "__main__":
    janela = tk.Tk()
    TaskManager(janela)
    janela.mainloop()
