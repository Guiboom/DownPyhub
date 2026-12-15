REM Cria arquivo novo. A cada atualização grande, o arquivo main.exe é recriado com esse .bat.
@echo off
cd /d "%~dp0"

echo [1/4] Instalando/atualizando o PyInstaller...
python -m pip install -U pyinstaller
if errorlevel 1 goto erro

echo.
echo [2/4] Limpando builds antigos...
if exist build rmdir /s /q build
if exist PyDownloader.exe del /f /q PyDownloader.exe

echo.
echo [3/4] Gerando o PyDownloader.exe na raiz...
python -m PyInstaller --noconfirm --clean --distpath . main.spec
if errorlevel 1 goto erro

echo.
echo [4/4] Montando o pacote para distribuir...
if exist release rmdir /s /q release
mkdir release
powershell -NoProfile -Command "Compress-Archive -Path 'PyDownloader.exe','instalar.bat' -DestinationPath 'release\PyDownloader.zip' -Force"
if errorlevel 1 goto erro

echo.
echo Pronto! Arquivos gerados:
echo   PyDownloader.exe
echo   release\PyDownloader.zip
pause
exit /b 0

:erro
echo.
echo Deu erro. Leia a mensagem acima.
pause
exit /b 1