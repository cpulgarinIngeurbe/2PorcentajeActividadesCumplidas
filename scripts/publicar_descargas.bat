@echo off
rem Lo abre la extension ACC al terminar las descargas. Tambien se puede abrir a mano.
set JAVA_HOME=%LOCALAPPDATA%\pac-jdk17
set FIREBASE_SERVICE_ACCOUNT_JSON=%USERPROFILE%\Secrets\pac-ingeurbe-firebase-adminsdk-fbsvc-c77da174fa.json
set PATH=%JAVA_HOME%\bin;%PATH%
rem pythonw: solo la ventana, sin consola negra
start "" pythonw "%~dp0publicar_descargas.py" %*
