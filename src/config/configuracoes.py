import os
import json

from src.utils.caminhos import get_base_path


def salvar_config(config):
    caminho = os.path.join(
        get_base_path(),
        "config.json"
    )

    try:
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(config, arquivo, indent=4)

    except Exception as erro:
        print("Erro ao salvar configuração:", erro)


def carregar_config():
    padrao = {
        "download_path": os.path.join(
            os.path.expanduser("~"),
            "Downloads"
        ),
        "default_type": "MP4 (VÍDEO)",
        "default_quality": "1080p (Full HD)"
    }

    caminho = os.path.join(
        get_base_path(),
        "config.json"
    )

    if not os.path.exists(caminho):
        salvar_config(padrao)
        return padrao

    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            config_lida = json.load(arquivo)

        padrao.update(config_lida)

        return padrao

    except (OSError, json.JSONDecodeError) as erro:
        print("Erro ao carregar configuração:", erro)
        return padrao