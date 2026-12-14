TIPO_VIDEO = "MP4 (VÍDEO)"
TIPO_AUDIO = "MP3 (ÁUDIO)"

TIPOS = [TIPO_VIDEO, TIPO_AUDIO]

QUALIDADES_AUDIO = [
    "48kbps (Baixa)",
    "128kbps (Normal)",
    "192kbps (Alta)",
    "256kbps (Premium)",
]

QUALIDADES_VIDEO = [
    "4320p (8K)",
    "2160p (4K)",
    "1440p (2K)",
    "1080p (Full HD)",
    "720p (HD)",
    "480p (SD)",
    "360p (SD)",
    "240p (SD)",
    "144p",
]

QUALIDADE_PADRAO = {
    TIPO_AUDIO: "128kbps (Normal)",
    TIPO_VIDEO: "1080p (Full HD)",
}


def qualidades_do_tipo(tipo):
    if tipo == TIPO_AUDIO:
        return QUALIDADES_AUDIO
    return QUALIDADES_VIDEO