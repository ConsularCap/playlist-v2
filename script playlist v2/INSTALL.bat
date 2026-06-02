@echo off
chcp 65001 >nul
title YouTube & Spotify Downloader - Instalare

echo.
echo ════════════════════════════════════════════════════════════
echo          YouTube ^& Spotify Downloader - INSTALARE
echo ════════════════════════════════════════════════════════════
echo.

:: ─────────────────────────────────────────
::  Verifică drepturi de Administrator
:: ─────────────────────────────────────────
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo  [!] Acest script necesita drepturi de Administrator.
    echo  [!] Click dreapta pe INSTALL.bat si alege "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo  [*] Drepturi Administrator: OK
echo.

:: ─────────────────────────────────────────
::  Pasul 1 - Instalează Chocolatey
:: ─────────────────────────────────────────
echo  [1/4] Verificare Chocolatey...
where choco >nul 2>&1
if %errorLevel% neq 0 (
    echo  [*] Se instaleaza Chocolatey...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))"
    if %errorLevel% neq 0 (
        echo  [X] Eroare la instalarea Chocolatey!
        pause
        exit /b 1
    )
    echo  [OK] Chocolatey instalat!
) else (
    echo  [OK] Chocolatey deja instalat.
)

:: ─────────────────────────────────────────
::  Pasul 2 - Instalează ffmpeg
:: ─────────────────────────────────────────
echo.
echo  [2/4] Verificare ffmpeg...
where ffmpeg >nul 2>&1
if %errorLevel% neq 0 (
    echo  [*] Se instaleaza ffmpeg...
    choco install ffmpeg -y
    if %errorLevel% neq 0 (
        echo  [X] Eroare la instalarea ffmpeg!
        pause
        exit /b 1
    )
    echo  [OK] ffmpeg instalat!
) else (
    echo  [OK] ffmpeg deja instalat.
)

:: ─────────────────────────────────────────
::  Pasul 3 - Verifică Python
:: ─────────────────────────────────────────
echo.
echo  [3/4] Verificare Python...
where python >nul 2>&1
if %errorLevel% neq 0 (
    echo  [*] Se instaleaza Python...
    choco install python -y
    if %errorLevel% neq 0 (
        echo  [X] Eroare la instalarea Python!
        pause
        exit /b 1
    )
    echo  [OK] Python instalat!
    :: Reîncarcă PATH după instalare Python
    call refreshenv
) else (
    echo  [OK] Python deja instalat.
)

:: ─────────────────────────────────────────
::  Pasul 4 - Instalează yt-dlp și spotdl
:: ─────────────────────────────────────────
echo.
echo  [4/4] Instalare yt-dlp si spotdl...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install yt-dlp spotdl
if %errorLevel% neq 0 (
    echo  [X] Eroare la instalarea yt-dlp / spotdl!
    pause
    exit /b 1
)
echo  [OK] yt-dlp si spotdl instalate!

:: ─────────────────────────────────────────
::  Reîncarcă PATH sistem
:: ─────────────────────────────────────────
echo.
echo  [*] Se actualizeaza PATH-ul sistemului...
powershell -Command "[System.Environment]::SetEnvironmentVariable('Path', [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';C:\ProgramData\chocolatey\bin', 'Machine')" >nul 2>&1

:: ─────────────────────────────────────────
::  Gata!
:: ─────────────────────────────────────────
echo.
echo ════════════════════════════════════════════════════════════
echo  [OK] Instalare finalizata cu succes!
echo.
echo  Acum poti rula: youtube_mp3_menu.exe
echo ════════════════════════════════════════════════════════════
echo.
pause
