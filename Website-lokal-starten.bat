@echo off
rem ============================================================================
rem  Website lokal starten  -  einfach doppelklicken.
rem  Baut die Website neu und oeffnet sie im Browser unter http://localhost:8000/
rem  (nur auf diesem Rechner sichtbar). Zum Beenden das schwarze Fenster schliessen.
rem
rem  Beim ersten Mal wird, falls noetig, im Projektordner eine eigene Python-
rem  Umgebung (.venv) angelegt und alles Noetige installiert (Internet noetig).
rem ============================================================================
setlocal EnableExtensions
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
title Website lokal starten
echo.
echo  Website lokal starten
echo  ---------------------
echo.

set "PY="
set "BASIS="

rem --- 1. Projekt-eigene Umgebung (.venv), falls schon vorhanden
if exist ".venv\Scripts\python.exe" call :pruefe ".venv\Scripts\python.exe"
if defined PY goto :start

rem --- 2. bisherige Conda-Umgebung "website_py313" (wie im alten run_website.ps1)
for %%R in ("%USERPROFILE%\miniconda3" "%USERPROFILE%\anaconda3" "%LOCALAPPDATA%\miniconda3" "%LOCALAPPDATA%\anaconda3" "%USERPROFILE%\miniforge3" "%USERPROFILE%\mambaforge" "C:\ProgramData\miniconda3" "C:\ProgramData\anaconda3") do if not defined PY if exist "%%~R\envs\website_py313\python.exe" call :pruefe "%%~R\envs\website_py313\python.exe"
if defined PY goto :start

rem --- 3. Python aus dem Suchpfad (py-Launcher oder python)
if not defined PY call :pruefe_cmd "py -3"
if not defined PY call :pruefe_cmd "python"
if defined PY goto :start

rem --- 4. Nichts Passendes gefunden: eigene Umgebung anlegen
call :basis_python
if not defined BASIS goto :kein_python
echo  Erste Einrichtung: eigene Python-Umgebung wird angelegt (dauert ca. 1 Minute) ...
%BASIS% -m venv .venv
if errorlevel 1 goto :fehler_venv
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :fehler_pip
call :pruefe ".venv\Scripts\python.exe"
if not defined PY goto :fehler_pip

:start
echo  Verwende Python: %PY%
echo.
%PY% tools\lokal_starten.py
if errorlevel 1 goto :fehler_lauf
goto :ende

:pruefe
rem  %~1 = Pfad zu python.exe; gueltig, wenn die noetigen Pakete vorhanden sind
"%~1" -c "import yaml, markdown_it, PIL" >nul 2>&1
if not errorlevel 1 set PY="%~1"
exit /b 0

:pruefe_cmd
rem  %~1 = Befehl (z. B. py -3); gueltig, wenn die noetigen Pakete vorhanden sind
%~1 -c "import yaml, markdown_it, PIL" >nul 2>&1
if not errorlevel 1 set PY=%~1
exit /b 0

:basis_python
py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 set "BASIS=py -3"
if defined BASIS exit /b 0
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "BASIS=python"
exit /b 0

:kein_python
echo  FEHLER: Es wurde kein Python gefunden.
echo  Bitte Python 3.12 oder neuer installieren (https://www.python.org/downloads/,
echo  Haken bei "Add python.exe to PATH" setzen) und diese Datei erneut doppelklicken.
goto :ende

:fehler_venv
echo.
echo  FEHLER: Die Python-Umgebung konnte nicht angelegt werden.
goto :ende

:fehler_pip
echo.
echo  FEHLER: Die benoetigten Pakete konnten nicht installiert werden.
echo  Ist der Rechner mit dem Internet verbunden (ggf. Firmen-Proxy)? Alternativ in einer
echo  Conda-Eingabeaufforderung:  conda activate website_py313  und dann
echo  pip install -r requirements.txt
goto :ende

:fehler_lauf
echo.
echo  Die Website konnte nicht gestartet werden (siehe Meldung oben).

:ende
echo.
pause
endlocal
