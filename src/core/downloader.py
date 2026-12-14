import os
import subprocess
import re

from src.utils.caminhos import (
    localizar_ytdlp,
    get_ffmpeg_path
)

def montar_comando(download):
    comando_base = localizar_ytdlp()
    

    if not comando_base:
        raise FileNotFoundError(
            "O yt-dlp não foi encontrado."
        )

    ffmpeg_path = get_ffmpeg_path()

    if not ffmpeg_path:
        raise FileNotFoundError(
            "O FFmpeg não foi encontrado."
        )

    pasta = download["pasta"]
    tipo = download["tipo"]
    qualidade = download["qualidade"]
    link = download["link"]

    if tipo.upper().startswith("MP3"):
        mapa_audio = {
            "48kbps (Baixa)": ("48K", "48kbps"),
            "128kbps (Normal)": ("128K", "128kbps"),
            "192kbps (Alta)": ("192K", "192kbps"),
            "256kbps (Premium)": ("256K", "256kbps")
        }

        match = re.match(r"\s*(\d+)\s*k", qualidade, re.IGNORECASE)

        if not match:
            raise ValueError(f"Qualidade de áudio inválida: {qualidade!r}")

        kbps = match.group(1)
        bitrate, tag = f"{kbps}K", f"{kbps}kbps"

        output = os.path.join(
            pasta,
            f"%(title)s [{tag}].%(ext)s"
        )

        argumentos = [
            "-x",
            "--audio-format", "mp3",
            "--audio-quality", bitrate
        ]

    else:
        mapa_video = {
            "4320p (8K)": 4320,
            "2160p (4K)": 2160,
            "1440p (2K)": 1440,
            "1080p (Full HD)": 1080,
            "720p (HD)": 720,
            "480p (SD)": 480,
            "360p (SD)": 360,
            "240p (SD)": 240,
            "144p": 144
        }

        altura = mapa_video[qualidade]

        output = os.path.join(
            pasta,
            f"%(title)s [{altura}p].%(ext)s"
        )

        formato = (
            f"bestvideo[ext=mp4][height<={altura}]"
            f"+bestaudio[ext=m4a]/best[ext=mp4]/best"
        )

        argumentos = [
            "-f", formato,
            "--merge-output-format", "mp4"
        ]

    return comando_base + [
        *argumentos,

        "--ffmpeg-location", ffmpeg_path,
        "--no-overwrites",

        "--retries", "10",
        "--fragment-retries", "20",
        "--file-access-retries", "10",
        "--retry-sleep", "2",

        "--abort-on-unavailable-fragments",

        "--no-warnings",
        "--quiet",

        "-o", output,
        link
    ]
    
def executar_download(
    id_download,
    download,
    atualizar_item,
    atualizar_contador
):
    try:
        atualizar_item(
            id_download,
            status="Baixando"
        )

        atualizar_contador()

        os.makedirs(
            download["pasta"],
            exist_ok=True
        )

        comando = montar_comando(download)

        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=1800
        )

        if resultado.returncode == 0:
            atualizar_item(
                id_download,
                status="Concluído"
            )

        else:
            mensagem = (
                resultado.stderr
                + "\n"
                + resultado.stdout
            )

            print(f"\nErro no download {id_download}:")
            print(mensagem)

            atualizar_item(
                id_download,
                status="Erro"
            )

    except subprocess.TimeoutExpired:
        print(
            f"Download {id_download}: tempo limite excedido."
        )

        atualizar_item(
            id_download,
            status="Erro"
        )

    except Exception as erro:
        print(
            f"Erro no download {id_download}: {erro}"
        )

        atualizar_item(
            id_download,
            status="Erro"
        )

    finally:
        atualizar_contador()