import queue
import threading

from src.config.opcoes import TIPO_AUDIO


class GerenciadorFila:
    def __init__(self, executar_download, max_simultaneos=3):
        self._executar_download = executar_download
        self._max_simultaneos = max_simultaneos

        self._fila = queue.Queue()
        self._downloads = {}
        self._contador = 0
        self._lock = threading.Lock()

        # A interface define este callback (chamado de qualquer thread)
        self.ao_alterar = None

    # -------------------------------------------------
    # Notificação
    # -------------------------------------------------

    def _notificar(self):
        if self.ao_alterar:
            self.ao_alterar()

    # -------------------------------------------------
    # Operações
    # -------------------------------------------------

    def adicionar(self, link, tipo, qualidade, pasta):
        with self._lock:
            self._contador += 1
            id_download = self._contador

            self._downloads[id_download] = {
                "titulo": f"Download {id_download}",
                "tipo": "MP3" if tipo == TIPO_AUDIO else "MP4",
                "qualidade": qualidade,
                "status": "Aguardando",
            }

        # Cada tarefa guarda suas próprias configurações
        self._fila.put((
            id_download,
            {
                "link": link,
                "tipo": tipo,
                "qualidade": qualidade,
                "pasta": pasta,
            },
        ))

        self._notificar()
        return id_download

    def atualizar_item(self, id_download, **alteracoes):
        """Passado ao executar_download como callback."""
        with self._lock:
            if id_download not in self._downloads:
                return
            self._downloads[id_download].update(alteracoes)

        self._notificar()

    def atualizar_contador(self):
        """Passado ao executar_download como callback."""
        self._notificar()

    def remover_aguardando(self, ids):
        """Só remove downloads que ainda não começaram."""
        removidos = 0

        with self._lock:
            for id_download in ids:
                dados = self._downloads.get(id_download)

                if dados and dados["status"] == "Aguardando":
                    dados["status"] = "Removido"
                    removidos += 1

        if removidos:
            self._notificar()

        return removidos

    def limpar_concluidos(self):
        finais = ("Concluído", "Erro", "Removido")

        with self._lock:
            ids = [
                i for i, d in self._downloads.items()
                if d["status"] in finais
            ]

            for i in ids:
                del self._downloads[i]

        self._notificar()

    # -------------------------------------------------
    # Consultas
    # -------------------------------------------------

    def listar(self):
        with self._lock:
            return [
                (i, dados.copy())
                for i, dados in sorted(self._downloads.items())
            ]

    def contagem(self):
        """Retorna (aguardando, baixando)."""
        with self._lock:
            status = [d["status"] for d in self._downloads.values()]

        return status.count("Aguardando"), status.count("Baixando")

    # -------------------------------------------------
    # Threads
    # -------------------------------------------------

    def iniciar(self):
        for _ in range(self._max_simultaneos):
            threading.Thread(
                target=self._trabalhador,
                daemon=True
            ).start()

    def _trabalhador(self):
        while True:
            tarefa = self._fila.get()

            try:
                if tarefa is None:
                    return

                id_download, download = tarefa

                with self._lock:
                    dados = self._downloads.get(id_download)

                    if dados is None or dados["status"] == "Removido":
                        continue

                self._executar_download(
                    id_download,
                    download,
                    self.atualizar_item,
                    self.atualizar_contador,
                )

            finally:
                if tarefa is not None:
                    self._fila.task_done()