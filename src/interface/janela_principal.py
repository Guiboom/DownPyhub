import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from src.config.configuracoes import carregar_config, salvar_config
from src.config.opcoes import (
    TIPOS,
    QUALIDADE_PADRAO,
    qualidades_do_tipo,
)
from src.core.downloader import executar_download
from src.core.fila import GerenciadorFila
from src.interface.janela_fila import JanelaFila


class JanelaPrincipal:
    def __init__(self):
        self.config = carregar_config()

        self.root = tk.Tk()
        self.root.title("PyMediaDownloader")
        self.root.geometry("500x570")
        self.root.resizable(False, False)

        self.fila = GerenciadorFila(
            executar_download,
            max_simultaneos=3
        )
        self.fila.ao_alterar = self._ao_alterar_fila

        self.janela_fila = JanelaFila(self.root, self.fila)

        self._criar_widgets()

    # -------------------------------------------------
    # Execução
    # -------------------------------------------------

    def executar(self):
        self.fila.iniciar()
        self.root.mainloop()

    # -------------------------------------------------
    # Atualização vinda das threads de download
    # -------------------------------------------------

    def _ao_alterar_fila(self):
        # Pode ser chamado de outra thread
        try:
            self.root.after(0, self._sincronizar)
        except (RuntimeError, tk.TclError):
            pass

    def _sincronizar(self):
        aguardando, baixando = self.fila.contagem()

        self._status(
            f"Na fila: {aguardando} | Baixando: {baixando}",
            "blue"
        )

        self.janela_fila.sincronizar()

    def _status(self, texto, cor="blue"):
        self.status_label.config(text=texto, fg=cor)

    # -------------------------------------------------
    # Ações dos botões
    # -------------------------------------------------

    def _atualizar_qualidades(self, event=None):
        tipo = self.variavel_tipo.get()

        self.dropdown_qualidade["values"] = qualidades_do_tipo(tipo)
        self.variavel_qualidade.set(QUALIDADE_PADRAO[tipo])

    def _alterar_pasta(self):
        pasta = filedialog.askdirectory(
            initialdir=self.config.get("download_path", "")
        )

        if pasta:
            self.config["download_path"] = pasta
            salvar_config(self.config)
            self.label_caminho.config(text=pasta)

    def _abrir_pasta(self):
        pasta = self.config.get("download_path")

        if pasta and os.path.isdir(pasta):
            try:
                os.startfile(pasta)
            except OSError as erro:
                messagebox.showerror(
                    "Erro",
                    f"Não foi possível abrir a pasta.\n{erro}"
                )
        else:
            messagebox.showerror(
                "Pasta inválida",
                "A pasta de downloads não existe."
            )

    def _adicionar_download(self):
        link = self.input_link.get().strip()

        if not link:
            self._status("Informe um link válido.", "red")
            return

        id_download = self.fila.adicionar(
            link=link,
            tipo=self.variavel_tipo.get(),
            qualidade=self.variavel_qualidade.get(),
            pasta=self.config["download_path"]
        )

        self.input_link.delete(0, tk.END)

        # _sincronizar() (disparado pela fila) mostra o contador
        self._status(
            f"Download {id_download} adicionado à fila.",
            "green"
        )

    # -------------------------------------------------
    # Widgets
    # -------------------------------------------------

    def _criar_widgets(self):
        root = self.root

        tk.Label(
            root,
            text="PyMediaDownloader",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        # Link
        tk.Label(
            root, text="Link:", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20)

        self.input_link = tk.Entry(root, width=45)
        self.input_link.pack(padx=20, pady=5)

        # Tipo
        tk.Label(
            root, text="Tipo:", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20)

        self.variavel_tipo = tk.StringVar(
            value=self.config["default_type"]
        )

        self.dropdown_tipo = ttk.Combobox(
            root,
            textvariable=self.variavel_tipo,
            values=TIPOS,
            state="readonly",
            width=42
        )
        self.dropdown_tipo.pack(padx=20, pady=5)
        self.dropdown_tipo.bind(
            "<<ComboboxSelected>>",
            self._atualizar_qualidades
        )

        # Qualidade
        tk.Label(
            root, text="Qualidade:", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20)

        self.variavel_qualidade = tk.StringVar(
            value=self.config["default_quality"]
        )

        self.dropdown_qualidade = ttk.Combobox(
            root,
            textvariable=self.variavel_qualidade,
            values=qualidades_do_tipo(self.variavel_tipo.get()),
            state="readonly",
            width=42
        )
        self.dropdown_qualidade.pack(padx=20, pady=5)

        # Status
        self.status_label = tk.Label(
            root, text="Pronto", fg="gray", wraplength=450
        )
        self.status_label.pack(pady=8)

        # Pasta
        tk.Label(
            root,
            text="Local do download:",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20)

        self.label_caminho = tk.Label(
            root,
            text=self.config["download_path"],
            wraplength=430
        )
        self.label_caminho.pack(anchor="w", padx=20)

        tk.Button(
            root, text="Alterar Pasta", command=self._alterar_pasta
        ).pack(pady=5)

        tk.Button(
            root,
            text="Pasta download",
            font=("Arial", 10, "bold"),
            bg="#A5960D",
            fg="white",
            width=20,
            command=self._abrir_pasta
        ).pack(pady=6)

        tk.Button(
            root,
            text="Adicionar à fila",
            font=("Arial", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            width=20,
            command=self._adicionar_download
        ).pack(pady=6)

        tk.Button(
            root,
            text="Lista de downloads",
            font=("Arial", 11, "bold"),
            width=20,
            command=self.janela_fila.abrir
        ).pack(pady=6)