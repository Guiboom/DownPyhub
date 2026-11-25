import os
import sys
import shutil


def get_base_path():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)

    return os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
    )


def get_ffmpeg_path():
    if getattr(sys, "frozen", False):
        caminho = os.path.join(sys._MEIPASS, "ffmpeg.exe")

        if os.path.isfile(caminho):
            return caminho

    caminho_local = os.path.join(
        get_base_path(),
        "ffmpeg",
        "ffmpeg.exe"
    )

    if os.path.isfile(caminho_local):
        return caminho_local

    return shutil.which("ffmpeg")


def localizar_ytdlp():
    caminho = shutil.which("yt-dlp")

    if caminho:
        return [caminho]

    caminho_local = os.path.join(
        get_base_path(),
        "yt-dlp.exe"
    )

    if os.path.isfile(caminho_local):
        return [caminho_local]

    if not getattr(sys, "frozen", False):
        return [sys.executable, "-m", "yt_dlp"]

    return None