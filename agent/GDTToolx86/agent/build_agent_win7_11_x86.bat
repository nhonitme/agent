@echo off
setlocal
cd /d "%~dp0"

:: Python 3.8.10 32-bit (Win7 x86). Thuong cai vao Python38-32.
if defined PY38_X86 goto :python_selected
set "PY38_X86=%LOCALAPPDATA%\Programs\Python\Python38-32\python.exe"
if not exist "%PY38_X86%" set "PY38_X86=C:\Python38-32\python.exe"
if not exist "%PY38_X86%" set "PY38_X86=%ProgramFiles(x86)%\Python38-32\python.exe"

:python_selected
set "VENV_DIR=%~dp0.venv-win7-x86"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"
set "DIST_DIR=%~dp0dist\win7-win11-x86"
set "WORK_DIR=%~dp0build\win7-win11-x86"

echo === Build AMConnectGDT cho Windows 7 SP1 / 10 x86 32-bit ===
echo.

if exist "%VENV_PY%" goto :have_venv

if exist "%PY38_X86%" goto :make_venv
echo [LOI] Khong tim thay Python 3.8.10 x86 tai:
echo       %LOCALAPPDATA%\Programs\Python\Python38-32\python.exe
echo       C:\Python38-32\python.exe
echo.
echo Tai Python 3.8.10 Windows x86 installer:
echo   https://www.python.org/ftp/python/3.8.10/python-3.8.10.exe
echo Cai dat roi chay lai script.
exit /b 1

:make_venv
echo [1/5] Kiem tra Python la ban 32-bit...
"%PY38_X86%" -c "import struct,sys; assert sys.version_info[:3]==(3,8,10), sys.version; bits=struct.calcsize('P')*8; assert bits==32, 'Can Python 3.8.10 x86, dang la {}-bit'.format(bits)"
if errorlevel 1 (
    echo [LOI] Can Python 3.8.10 x86 32-bit, khong dung ban x64.
    exit /b 1
)

echo [2/5] Tao virtual environment Python 3.8 x86...
"%PY38_X86%" -m venv "%VENV_DIR%"
if errorlevel 1 exit /b 1
goto :check_venv

:have_venv
echo [1/5] Da co virtual environment Python 3.8 x86.
echo [2/5] Bo qua tao venv.

:check_venv
echo [3/5] Kiem tra venv dung Python 3.8 32-bit...
"%VENV_PY%" -c "import struct,sys; assert sys.version_info[:3]==(3,8,10), sys.version; assert struct.calcsize('P')*8==32, 'venv khong phai 32-bit'"
if errorlevel 1 (
    echo [LOI] Build Windows 7 x86 bat buoc dung Python 3.8.10 32-bit.
    echo       Xoa thu muc .venv-win7-x86 roi chay lai sau khi cai Python x86.
    exit /b 1
)

echo [4/5] Cai bo thu vien da khoa phien ban...
"%VENV_PY%" -m pip install --only-binary=:all: -r requirements_win7.txt
if errorlevel 1 exit /b 1
"%VENV_PY%" -m pip check
if errorlevel 1 exit /b 1

echo Kiem tra source va regression tests tren Python 3.8 x86...
"%VENV_PY%" -m py_compile local_agent.py
if errorlevel 1 exit /b 1
"%VENV_PY%" -m unittest discover -s tests -p "test_*.py" -v
if errorlevel 1 exit /b 1

echo [5/5] Dong goi executable 32-bit ^(AMConnectGDT.spec + curl_cffi^)...
"%VENV_PY%" -m PyInstaller ^
    --clean ^
    --noconfirm ^
    --distpath "%DIST_DIR%" ^
    --workpath "%WORK_DIR%" ^
    AMConnectGDT.spec
if errorlevel 1 exit /b 1

if not exist "%DIST_DIR%\AMConnectGDT.exe" (
    echo [LOI] Khong thay %DIST_DIR%\AMConnectGDT.exe
    exit /b 1
)

"%VENV_PY%" -c "import pefile; p=pefile.PE(r'%DIST_DIR%\AMConnectGDT.exe'); assert p.FILE_HEADER.Machine==0x14c, 'EXE khong phai x86'; assert p.OPTIONAL_HEADER.Magic==0x10b, 'EXE khong phai PE32'; print('PE32 x86 OK')"
if errorlevel 1 exit /b 1

copy /Y config.env.example "%DIST_DIR%\config.env.example" >nul
if errorlevel 1 exit /b 1
copy /Y requirements_win7.txt "%DIST_DIR%\requirements_win7.txt" >nul
if errorlevel 1 exit /b 1
if exist README_WIN7_11.md copy /Y README_WIN7_11.md "%DIST_DIR%\README_WIN7_11.md" >nul

echo.
echo [OK] Da tao ban Windows 7 SP1 / 10 x86 32-bit:
echo      %DIST_DIR%\AMConnectGDT.exe
echo.
echo Luu y: may Win7 32-bit chi chay duoc ban nay, khong chay ban x64.
endlocal
