# TaskManager

Sistema desktop de tarefas e agendamentos feito em Python + Tkinter.

**Aluno:** Noah Ben Ariel Haddad Ferreira

## Como executar

Requisito: Python 3.10 ou mais novo (o Tkinter já vem com o Python no Windows).

```
python main.py
```

Na primeira execução, o programa cria `tarefas.json` com 3 tarefas de exemplo. Os compromissos ficam em `agenda.json` e o nome do usuário em `config.json`. Todos esses arquivos ficam na mesma pasta do `main.py`.

## Telas

- **Início:** cartões com total de tarefas, pendentes, concluídas e compromissos futuros. Também mostra as próximas tarefas e os próximos agendamentos. Os números se atualizam sozinhos a cada alteração.
- **Tarefas:**
  - Formulário com título, descrição, responsável, prioridade, data, horário, status e a caixa "Tarefa concluída".
  - Tabela (`Treeview`) com as tarefas, pesquisa e filtros por prioridade e status.
  - Botões Nova tarefa, Editar, Concluir e Excluir. Duplo clique numa linha também abre a edição, e a tecla Delete exclui.
- **Agenda:** cadastro de compromisso (título, data, horário, local, descrição) e lista dos próximos agendamentos em ordem de data. A lista tem as opções de excluir e de mostrar compromissos passados.
- **Configurações:** nome do usuário exibido no topo e botão para apagar as tarefas concluídas.

## Validações (messagebox)

- Título obrigatório (máximo de 80 caracteres).
- Prioridade obrigatória (Alta, Média ou Baixa).
- Data no formato `dd/mm/aaaa`, recusando datas que não existem, como 31/02.
- Horário no formato `hh:mm`, recusando horários como 25:00.
- Agenda:
  - Não aceita compromisso com data e horário que já passaram.
  - Avisa quando já existe outro compromisso no mesmo dia e horário.
- Pede confirmação antes de excluir.

## Componentes do Tkinter usados

`Tk`, `Frame`, `Label`, `Entry`, `Text`, `Button`, `ttk.Combobox`, `Checkbutton`, `ttk.Treeview`, `ttk.Scrollbar`, `messagebox`, `IntVar`/`StringVar`/`BooleanVar`.

Gerenciadores de layout: `pack()`, `grid()` e `place()` (a faixa laranja do topo e a barra colorida dos cartões).

Eventos: `command=` nos botões, `bind` para `<Enter>`/`<Leave>` (efeito ao passar o mouse), `<Double-1>`, `<Delete>`, `<<ComboboxSelected>>` e `<<TreeviewSelect>>`.

Funções principais: `salvar_tarefa`, `editar_tarefa`, `excluir_tarefa`, `concluir_tarefa`, `limpar_formulario_tarefa`, `agendar` e `atualizar_indicadores`.
