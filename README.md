# TaskManager

Sistema desktop de tarefas e agendamentos feito em Python + Tkinter.

**Aluno:** Noah Ben Ariel Haddad Ferreira

## Como executar

Requisito: Python 3.10 ou mais novo (o Tkinter já vem com o Python no Windows).

```
python main.py
```

## Estrutura de entrega

```
TaskManager/
├── main.py         abre a janela e inicia o programa
├── tarefas.py      dados e regras das tarefas (JSON, validação, cadastro, filtros, contadores)
├── agenda.py       dados e regras dos compromissos
├── interface.py    telas em Tkinter: menu, dashboard, tarefas, agenda, configurações
└── tarefas.json    tarefas salvas (vem com 3 exemplos)
```

O programa também cria `agenda.json` (compromissos) e `config.json` (nome do usuário) quando são usados.

## Requisitos mínimos

| Requisito | Onde está |
|---|---|
| ✅ Janela principal | `interface.py` → `TaskManager.__init__`: `title`, `geometry("1240x720")`, `minsize(1180, 660)`, `resizable` |
| ✅ Menu lateral | `criar_menu`: `Frame` com os botões Início, Tarefas, Agenda e Configurações |
| ✅ Dashboard | `criar_tela_inicio`: cartões Tarefas, Pendentes, Concluídas e Compromissos futuros, mais as próximas tarefas e os próximos agendamentos |
| ✅ Cadastro de tarefas | `criar_tela_tarefas`: título, descrição, responsável, prioridade, data, horário e status |
| ✅ Combobox | Prioridade, Status e os filtros (`ttk.Combobox`) |
| ✅ Entry | Título, responsável, data, horário, pesquisa e campos da agenda |
| ✅ Text | Descrição da tarefa e do compromisso |
| ✅ Button | Menu, Salvar, Limpar, Nova tarefa, Editar, Concluir, Excluir e Agendar |
| ✅ Frame | Topo, menu, área de conteúdo e cartões |
| ✅ Treeview | Lista de tarefas, próximas tarefas e lista de agendamentos |
| ✅ Cadastro de agendamento | `criar_tela_agenda`: título, data, horário, local e descrição |
| ✅ Botão salvar | `salvar_tarefa` |
| ✅ Botão editar | `editar_tarefa` (ou duplo clique na linha) |
| ✅ Botão excluir | `excluir_tarefa` (ou tecla Delete), com confirmação |
| ✅ Botão concluir | `concluir_tarefa` |
| ✅ Validação dos campos | `tarefas.validar_tarefa` e `agenda.validar_compromisso` |
| ✅ Messagebox | `showwarning` nos erros, `showinfo` nos avisos e `askyesno` nas confirmações |
| ✅ Atualização dos indicadores | `atualizar_indicadores` roda depois de cada cadastro, edição, conclusão ou exclusão |

## Partes da atividade

| Parte | O que foi feito |
|---|---|
| 1 — Janela principal | `tk.Tk()` com título, largura, altura, tamanho mínimo e redimensionamento controlado. Identidade visual em grafite e laranja |
| 2 — Menu lateral | Botões com fonte, tamanho, espaçamento, cor, estado `active`, efeito ao passar o mouse (`<Enter>`/`<Leave>`) e destaque da tela aberta |
| 3 — Dashboard | Cartões feitos com `Frame` e `Label`; os valores ficam em `IntVar` |
| 4 — Cadastro de tarefas | Tela "Nova tarefa" com todos os campos do PDF e o botão SALVAR TAREFA |
| 5 — Componentes | Label, Entry, Text, Button, Combobox, Checkbutton ("Tarefa concluída"), Frame e Treeview |
| 6 — Lista de tarefas | `Treeview` com ID, Tarefa, Responsável, Prioridade, Data, Horário e Status, com cor por prioridade |
| 7 — Botões de ação | + Nova tarefa, ✎ Editar, ✓ Concluir e ✕ Excluir, cada um chamando sua função |
| 8 — Agendamento | Tela Agenda com cadastro e a lista "Próximos agendamentos" em ordem de data |
| 9 — Eventos | `command=` em todos os botões; `bind` para hover, duplo clique, Delete, `<<ComboboxSelected>>` e `<<TreeviewSelect>>` |
| 10 — Validação | Título, data, horário e prioridade validados com `messagebox` |
| 11 — Contador automático | Ao concluir uma tarefa, Pendentes cai 1 e Concluídas sobe 1 na hora |
| ⭐ Desafio extra | Pesquisa por título ou responsável e filtros por prioridade (Todas/Alta/Média/Baixa) e status (Todos/Pendente/Em andamento/Concluída) |
| 🚀 Desafio avançado | As tarefas são salvas em `tarefas.json` e carregadas de novo quando o programa abre |

## Eventos e funções

| Evento | Função |
|---|---|
| SALVAR | `salvar_tarefa` |
| EDITAR | `editar_tarefa` |
| EXCLUIR | `excluir_tarefa` / `excluir_compromisso` |
| CONCLUIR | `concluir_tarefa` |
| LIMPAR | `limpar_formulario_tarefa` / `limpar_formulario_agenda` |
| AGENDAR | `agendar` |

## Validações

| Campo | Regra | Mensagem |
|---|---|---|
| Título | Obrigatório, até 80 caracteres | "Informe o título da tarefa." |
| Prioridade | Alta, Média ou Baixa | "Selecione a prioridade (Alta, Média ou Baixa)." |
| Data | `dd/mm/aaaa` e data que existe (31/02 é recusada) | "Data inválida. Use o formato dd/mm/aaaa..." |
| Horário | `hh:mm` entre 00:00 e 23:59 | "Horário inválido. Use o formato hh:mm..." |
| Compromisso | Título obrigatório; data e horário não podem ter passado | "A data e o horário do compromisso já passaram." |
| Conflito na agenda | Mesmo dia e horário de outro compromisso | Pergunta se quer agendar mesmo assim |

## Gerenciadores de layout

- `pack()`: topo, menu e organização das telas.
- `grid()`: formulários e cartões do dashboard.
- `place()`: faixa laranja do topo e barra colorida dos cartões.

## Critérios de avaliação

| Critério | Pontos | Como o sistema atende |
|---|---|---|
| Interface gráfica e organização | 2,0 | Topo, menu lateral, 4 telas, cartões e identidade visual própria |
| Utilização correta do Tkinter | 2,0 | Todos os componentes pedidos, `pack`/`grid`/`place`, variáveis do Tk e `ttk.Style` |
| Cadastro de tarefas | 1,5 | Cadastrar, editar, concluir, excluir, listar, pesquisar e filtrar |
| Sistema de agendamento | 1,5 | Cadastrar, listar em ordem, ver descrição, excluir e mostrar os passados |
| Eventos e funções | 1,0 | SALVAR, EDITAR, EXCLUIR, CONCLUIR, LIMPAR e AGENDAR, além de hover, duplo clique e teclado |
| Validação dos dados | 1,0 | Título, prioridade, data, horário, data passada e conflito de horário |
| Criatividade/usabilidade | 1,0 | Cores por prioridade, Checkbutton ligado ao Status, confirmação antes de excluir, nome do usuário configurável e dados salvos |
| **Total** | **10,0** | |
