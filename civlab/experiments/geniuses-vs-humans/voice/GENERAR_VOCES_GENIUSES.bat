@echo off
cd /d "%~dp0"
echo ==== 2 GENIUSES VS 1,000 HUMANS - Voz del narrador ====
python -m pip install --quiet --disable-pip-version-check requests 2>nul
:pedir
echo.
echo Pega tu clave de ElevenLabs con Ctrl+V y pulsa Enter.
echo (No se vera nada raro: es normal que la clave aparezca escrita.)
set "ELEVENLABS_API_KEY="
set /p ELEVENLABS_API_KEY=Clave: 
if "%ELEVENLABS_API_KEY%"=="" (
  echo No has pegado nada. Prueba otra vez con Ctrl+V.
  goto pedir
)
echo.
python generar_voces_geniuses.py
if errorlevel 1 (
  echo.
  echo *** Ha habido un error. Haz una captura de esta ventana y mandasela a Claude. ***
) else (
  echo.
  echo Terminado. Los audios estan en la carpeta voces_geniuses_v1.
  echo Comprimela en un ZIP y mandasela a Claude.
)
pause
