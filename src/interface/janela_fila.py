import tkinter as tk
from tkinter import ttk


class JanelaFila:
    def __init__(self, pai, fila):
        self.pai = pai
        self.fila = fila
        self.janela = None
        self.tabela = None

    # -------------------------------------------------
    # Abrir / fechar
    # -------------------------------------------------

    def abrir(self):
        if self.janela is not None and self.janela.winfo_exists():
            self.janela.lift()
            self.janela.focus_force()
            return

        self.janela = tk.Toplevel(self.pai)
        self.janela.title("Lista de downloads")
        self.janela.geometry("760x430")
        self.janela.minsize(650, 350)
        self.janela.protocol("WM_DELETE_WINDOW", self.fechar)

        self._criar_widgets()
        self.sincronizar()

    def fechar(self):
        if self.janela is not None:
            try:
                self.janela.destroy()
            except tk.TclError:
                pass

        self.janela = None
        self.tabela = None

    # -------------------------------------------------
    # Widgets
    # -------------------------------------------------

    def _criar_widgets(self):
        tk.Label(
            self.janela,
            text="Lista de downloads",
            font=("Arial", 15, "bold")
        ).pack(pady=12)

        frame_tabela = tk.Frame(self.janela)
        frame_tabela.pack(fill="both", expand=True, padx=12, pady=5)

        self.tabela = ttk.Treeview(
            frame_tabela,
            columns=("titulo", "tipo", "qualidade", "status"),
            show="headings",
            selectmode="extended"
        )

        colunas = [
            ("titulo", "Download", 300, "w"),
            ("tipo", "Tipo", 100, "center"),
            ("qualidade", "Qualidade", 130, "center"),
            ("status", "Status", 140, "center"),
        ]

        for chave, texto, largura, alinhamento in colunas:
            self.tabela.heading(chave, text=texto)
            self.tabela.column(
                chave,
                width=largura,
                minwidth=100,
                anchor=alinhamento
            )

        barra = ttk.Scrollbar(
            frame_tabela,
            orient="vertical",
            command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=barra.set)

        self.tabela.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        frame_botoes = tk.Frame(self.janela)
        frame_botoes.pack(pady=12)

        tk.Button(
            frame_botoes,
            text="Remover selecionados",
            command=self._remover_selecionados
        ).pack(side="left", padx=5)

        tk.Button(
            frame_botoes,
            text="Limpar concluídos",
            command=self.fila.limpar_concluidos
        ).pack(side="left", padx=5)

        tk.Button(
            frame_botoes,
            text="Voltar",
            width=12,
            command=self.fechar
        ).pack(side="left", padx=5)

    # -------------------------------------------------
    # Ações
    # -------------------------------------------------

    def _remover_selecionados(self):
        if self.tabela is None:
            return

        ids = [int(i) for i in self.tabela.selection()]
        self.fila.remover_aguardando(ids)

    # -------------------------------------------------
    # Sincronização com a fila
    # -------------------------------------------------

    def sincronizar(self):
        if self.tabela is None:
            return

        try:
            itens = [
                (i, d) for i, d in self.fila.listar()
                if d["status"] != "Removido"
            ]

            ids_validos = {str(i) for i, _ in itens}

            for item in self.tabela.get_children():
                if item not in ids_validos:
                    self.tabela.delete(item)

            for i, d in itens:
                valores = (
                    d["titulo"],
                    d["tipo"],
                    d["qualidade"],
                    d["status"]
                )

                if self.tabela.exists(str(i)):
                    self.tabela.item(str(i), values=valores)
                else:
                    self.tabela.insert(
                        "", "end", iid=str(i), values=valores
                    )

        except tk.TclError:
            # Janela fechada durante a atualização
            pass