@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYCMD="
if exist ".venv\Scripts\python.exe" set "PYCMD=.venv\Scripts\python.exe"
if not defined PYCMD if exist "%ProgramFiles%\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe" set "PYCMD=%ProgramFiles%\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe"
if defined PYCMD goto launch
where.exe py >nul 2>&1
if errorlevel 1 goto python
py -3 -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto launcher
:python
where.exe python >nul 2>&1
if errorlevel 1 goto missing
python -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if errorlevel 1 goto missing
set "PYCMD=python"
:launch
"%PYCMD%" -B start.py
goto done
:launcher
py -3 -B start.py
goto done
:missing
echo Python 3.11+ not found. Open SKILLS.md for the Codex instructions.
set "STATUS=1"
goto finish
:done
set "STATUS=%ERRORLEVEL%"
:finish
popd
pause
endlocal & exit /b %STATUS%
