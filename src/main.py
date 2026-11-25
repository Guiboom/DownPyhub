import os
import json
import queue
import threading
import subprocess
import tkinter as tk

from tkinter import ttk, filedialog, messagebox

from src.utils.caminhos import (
    get_base_path,
    get_ffmpeg_path,
    localizar_ytdlp
)

from src.core.downloader import (
    montar_comando,
    executar_download
)


# =====================================================
# CONFIGURAÇÕES
# =====================================================

MAX_DOWNLOADS_SIMULTANEOS = 3

fila_downloads = queue.Queue()
downloads = {}
contador_downloads = 0

lock_downloads = threading.Lock()
lock_atualizacao = threading.Lock()

janela_fila = None
tabela_downloads = None


# =====================================================
# CONFIGURAÇÃO DO PROGRAMA
# =====================================================




from src.config.configuracoes import (
    salvar_config,
    carregar_config
)

config = carregar_config()

# =====================================================
# INTERFACE PRINCIPAL
# =====================================================

root = tk.Tk()
root.title("PyMediaDownloader")
root.geometry("500x570")
root.resizable(False, False)


# =====================================================
# ATUALIZAÇÃO DA INTERFACE
# =====================================================

def atualizar_status_geral(texto, cor="blue"):
    root.after(
        0,
        lambda: status_label.config(
            text=texto,
            fg=cor
        )
    )


def atualizar_item(id_download, **alteracoes):
    """
    Atualiza os dados de um download e sua linha na tabela.
    """

    def atualizar():
        with lock_downloads:
            if id_download not in downloads:
                return

            downloads[id_download].update(alteracoes)

            dados = downloads[id_download].copy()

        if tabela_downloads is not None:
            if tabela_downloads.exists(str(id_download)):
                tabela_downloads.item(
                    str(id_download),
                    values=(
                        dados["titulo"],
                        dados["tipo"],
                        dados["qualidade"],
                        dados["status"]
                    )
                )

    root.after(0, atualizar)


def atualizar_contador():
    with lock_downloads:
        aguardando = sum(
            1 for item in downloads.values()
            if item["status"] == "Aguardando"
        )

        baixando = sum(
            1 for item in downloads.values()
            if item["status"] == "Baixando"
        )

    atualizar_status_geral(
        f"Na fila: {aguardando} | Baixando: {baixando}",
        "blue"
    )


# =====================================================
# QUALIDADES
# =====================================================

def atualizar_qualidades(event=None):
    if variavel_tipo.get() == "MP3 (ÁUDIO)":
        dropdown_qualidade["values"] = [
            "48kbps (Baixa)",
            "128kbps (Normal)",
            "192kbps (Alta)",
            "256kbps (Premium)"
        ]

        variavel_qualidade.set("128kbps (Normal)")

    else:
        dropdown_qualidade["values"] = [
            "4320p (8K)",
            "2160p (4K)",
            "1440p (2K)",
            "1080p (Full HD)",
            "720p (HD)",
            "480p (SD)",
            "360p (SD)",
            "240p (SD)",
            "144p"
        ]

        variavel_qualidade.set("1080p (Full HD)")


# =====================================================
# PASTAS
# =====================================================

def alterar_pasta():
    pasta = filedialog.askdirectory(
        initialdir=config.get("download_path", "")
    )

    if pasta:
        config["download_path"] = pasta
        salvar_config(config)

        label_caminho.config(text=pasta)


def abrir_pasta():
    pasta = config.get("download_path")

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


# =====================================================
# JANELA DA FILA DE DOWNLOADS
# =====================================================

def abrir_lista_downloads():
    global janela_fila, tabela_downloads

    if janela_fila is not None:
        try:
            if janela_fila.winfo_exists():
                janela_fila.lift()
                janela_fila.focus_force()
                return
        except tk.TclError:
            pass

    janela_fila = tk.Toplevel(root)
    janela_fila.title("Lista de downloads")
    janela_fila.geometry("760x430")
    janela_fila.minsize(650, 350)

    # Botão X da janela
    janela_fila.protocol(
        "WM_DELETE_WINDOW",
        fechar_lista_downloads
    )

    tk.Label(
        janela_fila,
        text="Lista de downloads",
        font=("Arial", 15, "bold")
    ).pack(pady=12)

    frame_tabela = tk.Frame(janela_fila)
    frame_tabela.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=5
    )

    colunas = (
        "titulo",
        "tipo",
        "qualidade",
        "status"
    )

    tabela_downloads = ttk.Treeview(
        frame_tabela,
        columns=colunas,
        show="headings",
        selectmode="extended"
    )

    tabela_downloads.heading("titulo", text="Download")
    tabela_downloads.heading("tipo", text="Tipo")
    tabela_downloads.heading("qualidade", text="Qualidade")
    tabela_downloads.heading("status", text="Status")

    tabela_downloads.column(
        "titulo",
        width=300,
        minwidth=180
    )

    tabela_downloads.column(
        "tipo",
        width=100,
        anchor="center"
    )

    tabela_downloads.column(
        "qualidade",
        width=130,
        anchor="center"
    )

    tabela_downloads.column(
        "status",
        width=140,
        anchor="center"
    )

    barra_vertical = ttk.Scrollbar(
        frame_tabela,
        orient="vertical",
        command=tabela_downloads.yview
    )

    tabela_downloads.configure(
        yscrollcommand=barra_vertical.set
    )

    tabela_downloads.pack(
        side="left",
        fill="both",
        expand=True
    )

    barra_vertical.pack(
        side="right",
        fill="y"
    )

    # Carrega os downloads existentes
    with lock_downloads:
        itens = list(downloads.items())

    for id_download, dados in itens:
        tabela_downloads.insert(
            "",
            "end",
            iid=str(id_download),
            values=(
                dados["titulo"],
                dados["tipo"],
                dados["qualidade"],
                dados["status"]
            )
        )

    frame_botoes = tk.Frame(janela_fila)
    frame_botoes.pack(pady=12)

    tk.Button(
        frame_botoes,
        text="Remover selecionados",
        command=remover_downloads_selecionados
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="Limpar concluídos",
        command=limpar_concluidos
    ).pack(side="left", padx=5)

    tk.Button(
        frame_botoes,
        text="Voltar",
        width=12,
        command=fechar_lista_downloads
    ).pack(side="left", padx=5)


def fechar_lista_downloads():
    global janela_fila, tabela_downloads

    if janela_fila is not None:
        try:
            janela_fila.destroy()
        except tk.TclError:
            pass

    janela_fila = None
    tabela_downloads = None


def remover_downloads_selecionados():
    if tabela_downloads is None:
        return

    selecionados = tabela_downloads.selection()

    if not selecionados:
        return

    removidos = 0

    for item_id in selecionados:
        id_download = int(item_id)

        with lock_downloads:
            dados = downloads.get(id_download)

            if dados is None:
                continue

            # Só remove downloads que ainda não começaram
            if dados["status"] != "Aguardando":
                continue

            dados["status"] = "Removido"
            removidos += 1

        tabela_downloads.delete(item_id)

    if removidos:
        atualizar_contador()


def limpar_concluidos():
    if tabela_downloads is None:
        return

    with lock_downloads:
        ids = [
            id_download
            for id_download, dados in downloads.items()
            if dados["status"] in (
                "Concluído",
                "Erro",
                "Removido"
            )
        ]

        for id_download in ids:
            downloads.pop(id_download, None)

    for item_id in tabela_downloads.get_children():
        if int(item_id) in ids:
            tabela_downloads.delete(item_id)

    atualizar_contador()

# =====================================================
# TRABALHADORES DA FILA
# =====================================================

def trabalhador():
    while True:
        tarefa = fila_downloads.get()

        try:
            if tarefa is None:
                return

            id_download, download = tarefa

            with lock_downloads:
                dados = downloads.get(id_download)

                if (
                    dados is None
                    or dados["status"] == "Removido"
                ):
                    continue

            executar_download(
                id_download,
                download,
                atualizar_item,
                atualizar_contador
            )

        finally:
            if tarefa is not None:
                fila_downloads.task_done()


def iniciar_trabalhadores():
    for _ in range(MAX_DOWNLOADS_SIMULTANEOS):
        thread = threading.Thread(
            target=trabalhador,
            daemon=True
        )

        thread.start()


# =====================================================
# ADICIONAR DOWNLOAD À FILA
# =====================================================

def adicionar_download():
    global contador_downloads

    link = input_link.get().strip()

    if not link:
        status_label.config(
            text="Informe um link válido.",
            fg="red"
        )
        return

    tipo = variavel_tipo.get()
    qualidade = variavel_qualidade.get()
    pasta = config["download_path"]

    contador_downloads += 1
    id_download = contador_downloads

    # Cada tarefa guarda suas próprias configurações
    download = {
        "link": link,
        "tipo": tipo,
        "qualidade": qualidade,
        "pasta": pasta
    }

    dados = {
        "titulo": f"Download {id_download}",
        "tipo": "MP3" if tipo == "MP3 (ÁUDIO)" else "MP4",
        "qualidade": qualidade,
        "status": "Aguardando"
    }

    with lock_downloads:
        downloads[id_download] = dados

    fila_downloads.put(
        (id_download, download)
    )

    # Limpa o campo após adicionar
    input_link.delete(0, tk.END)

    status_label.config(
        text=f"Download {id_download} adicionado à fila.",
        fg="green"
    )

    # Atualiza a janela da fila, se estiver aberta
    if (
        tabela_downloads is not None
        and janela_fila is not None
        and janela_fila.winfo_exists()
    ):
        tabela_downloads.insert(
            "",
            "end",
            iid=str(id_download),
            values=(
                dados["titulo"],
                dados["tipo"],
                dados["qualidade"],
                dados["status"]
            )
        )

    atualizar_contador()


# =====================================================
# INTERFACE PRINCIPAL
# =====================================================

tk.Label(
    root,
    text="PyMediaDownloader",
    font=("Arial", 16, "bold")
).pack(pady=10)

tk.Label(
    root,
    text="Link:",
    font=("Arial", 10, "bold")
).pack(anchor="w", padx=20)

input_link = tk.Entry(
    root,
    width=45
)

input_link.pack(
    padx=20,
    pady=5
)

tk.Label(
    root,
    text="Tipo:",
    font=("Arial", 10, "bold")
).pack(anchor="w", padx=20)

variavel_tipo = tk.StringVar(
    value=config["default_type"]
)

dropdown_tipo = ttk.Combobox(
    root,
    textvariable=variavel_tipo,
    values=[
        "MP4 (VÍDEO)",
        "MP3 (ÁUDIO)"
    ],
    state="readonly",
    width=42
)

dropdown_tipo.pack(
    padx=20,
    pady=5
)

dropdown_tipo.bind(
    "<<ComboboxSelected>>",
    atualizar_qualidades
)

tk.Label(
    root,
    text="Qualidade:",
    font=("Arial", 10, "bold")
).pack(anchor="w", padx=20)

variavel_qualidade = tk.StringVar(
    value=config["default_quality"]
)

dropdown_qualidade = ttk.Combobox(
    root,
    textvariable=variavel_qualidade,
    values=[
        "4320p (8K)",
        "2160p (4K)",
        "1440p (2K)",
        "1080p (Full HD)",
        "720p (HD)",
        "480p (SD)",
        "360p (SD)",
        "240p (SD)",
        "144p"
    ],
    state="readonly",
    width=42
)

dropdown_qualidade.pack(
    padx=20,
    pady=5
)

status_label = tk.Label(
    root,
    text="Pronto",
    fg="gray",
    wraplength=450
)

status_label.pack(pady=8)

tk.Label(
    root,
    text="Local do download:",
    font=("Arial", 10, "bold")
).pack(anchor="w", padx=20)

label_caminho = tk.Label(
    root,
    text=config["download_path"],
    wraplength=430
)

label_caminho.pack(
    anchor="w",
    padx=20
)

tk.Button(
    root,
    text="Alterar Pasta",
    command=alterar_pasta
).pack(pady=5)

tk.Button(
    root,
    text="Pasta download",
    font=("Arial", 10, "bold"),
    bg="#A5960D",
    fg="white",
    width=20,
    command=abrir_pasta
).pack(pady=6)

tk.Button(
    root,
    text="Adicionar à fila",
    font=("Arial", 11, "bold"),
    bg="#4CAF50",
    fg="white",
    width=20,
    command=adicionar_download
).pack(pady=6)

tk.Button(
    root,
    text="Lista de downloads",
    font=("Arial", 11, "bold"),
    width=20,
    command=abrir_lista_downloads
).pack(pady=6)


# =====================================================
# INICIALIZAÇÃO
# =====================================================

iniciar_trabalhadores()

root.mainloop()