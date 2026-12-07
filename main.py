"""
TaskManager — Sistema Desktop de Tarefas e Agendamentos
Python + Tkinter

Arquivo principal: abre a janela e inicia o programa.
    python main.py
"""
import tkinter as tk

from interface import TaskManager


def main():
    janela = tk.Tk()
    TaskManager(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
