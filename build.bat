@echo off
setlocal enabledelayedexpansion

echo Installing dependencies...
py -m pip install pyinstaller PyQt6

echo Building WATERMARK_OVERLAY.exe...
py -m PyInstaller --noconsole --onefile --name WATERMARK_OVERLAY --icon NONE overlay.py

if exist "sprite.png" (
    echo Copying sprite.png to dist folder...
    copy "sprite.png" "dist\sprite.png"
)

echo Done! The executable is in the 'dist' folder.
pause
