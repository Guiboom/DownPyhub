@echo off
cd /d "%~dp0"

echo ===============================
echo   PyDownloader - Instalador
echo ===============================
echo.

rem ---------- yt-dlp ----------
if exist "yt-dlp.exe" (
    echo yt-dlp ja esta instalado.
    goto ffmpeg
)

echo Baixando yt-dlp...
powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri 'https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe' -OutFile 'yt-dlp.exe'"
if errorlevel 1 goto erro

:ffmpeg
rem ---------- FFmpeg ----------
if exist "ffmpeg\ffmpeg.exe" if exist "ffmpeg\ffprobe.exe" (
    echo FFmpeg ja esta instalado.
    goto fim
)

echo Baixando FFmpeg (pode demorar)...
powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile 'ffmpeg.zip'"
if errorlevel 1 goto erro

echo Extraindo FFmpeg...
powershell -NoProfile -Command "Expand-Archive -Path 'ffmpeg.zip' -DestinationPath 'ffmpeg_tmp' -Force"
if errorlevel 1 goto erro

if not exist "ffmpeg" mkdir "ffmpeg"
powershell -NoProfile -Command "Copy-Item 'ffmpeg_tmp\*\bin\ffmpeg.exe','ffmpeg_tmp\*\bin\ffprobe.exe' -Destination 'ffmpeg' -Force"
if errorlevel 1 goto erro

rmdir /s /q ffmpeg_tmp
del ffmpeg.zip

:fim
echo.
echo Tudo pronto!
echo.
if exist "PyDownloader.exe" (
    set /p abrir="Deseja abrir o PyDownloader agora? (S/N): "
    if /i "%abrir%"=="S" start "" "PyDownloader.exe"
)
pause
exit /b 0

:erro
echo.
echo Ocorreu um erro. Verifique sua internet e tente de novo.
pause
exit /b 1