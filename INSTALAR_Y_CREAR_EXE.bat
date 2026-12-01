@echo off
setlocal
cd /d "%~dp0"
title AURA AI 0.5.7 - Instalador de escritorio
echo =============================================
echo       AURA AI 0.5.7 - WINDOWS DESKTOP
echo =============================================
echo Requisitos: Windows 10/11, Node.js 20+ y conexion a Internet.
echo El codigo fuente permanecera en esta carpeta.
echo.
where node >nul 2>nul || (echo ERROR: instala Node.js LTS desde https://nodejs.org/ ^& pause ^& exit /b 1)
where npm >nul 2>nul || (echo ERROR: npm no esta disponible. Reinstala Node.js. ^& pause ^& exit /b 1)
node -e "const v=process.versions.node.split('.')[0];if(+v<20)process.exit(1)" || (echo ERROR: se requiere Node.js 20 o superior. ^& pause ^& exit /b 1)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\build-pc-exe.ps1"
if errorlevel 1 (
  echo.
  echo No se pudo completar la compilacion. Revisa el mensaje anterior.
  pause
  exit /b 1
)
echo.
echo Compilacion terminada. Revisa la carpeta dist-pc.
pause
