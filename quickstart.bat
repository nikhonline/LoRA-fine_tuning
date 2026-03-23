@echo off
REM System Design Tutor - Quick Start Script
REM This script helps you quickly get started

echo.
echo ======================================================
echo  System Design Tutor - LoRA Fine-Tuning Platform
echo ======================================================
echo.

:menu
echo.
echo What would you like to do?
echo.
echo 1) Install dependencies
echo 2) Verify project setup
echo 3) List uploaded blogs
echo 4) Create sample blog
echo 5) Process blogs to training data
echo 6) Start interactive tutor
echo 7) Setup training (requires dependencies)
echo 8) Exit
echo.

set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto install
if "%choice%"=="2" goto verify
if "%choice%"=="3" goto list_blogs
if "%choice%"=="4" goto sample
if "%choice%"=="5" goto process
if "%choice%"=="6" goto tutor
if "%choice%"=="7" goto train
if "%choice%"=="8" goto end
goto menu

:install
echo.
echo Installing dependencies...
echo This may take a few minutes...
echo.
pip install -r requirements.txt
if %errorlevel% equ 0 (
    echo.
    echo ✓ Dependencies installed successfully!
) else (
    echo.
    echo ✗ Error installing dependencies
    echo Make sure you have Python 3.8+ and pip installed
)
pause
goto menu

:verify
echo.
echo Verifying project setup...
echo.
python scripts/utils.py --verify
pause
goto menu

:list_blogs
echo.
echo Uploaded blogs:
echo.
python scripts/blog_manager.py --list
pause
goto menu

:sample
echo.
echo Creating sample blog...
echo.
python scripts/utils.py --create-sample
echo.
echo Now uploading sample blog...
python scripts/blog_manager.py --upload sample_blog.md --title "System Design Sample"
pause
goto menu

:process
echo.
echo Processing blogs to training data...
echo.
python scripts/data_preprocessor.py --process --format qa_pairs
echo.
echo Showing statistics...
python scripts/data_preprocessor.py --info
pause
goto menu

:tutor
echo.
echo Starting interactive tutor...
echo Make sure Ollama is running! (ollama serve in another terminal)
echo.
python scripts/tutor.py --interactive
goto menu

:train
echo.
echo Setting up LoRA training...
echo.
python scripts/lora_trainer.py --model mistral --train
echo.
echo Next steps:
echo - Install: pip install peft transformers
echo - Train: python data/lora_trainer.py
echo - Create model: ollama create system-design-tutor -f Modelfile.lora
echo.
pause
goto menu

:end
echo.
echo Thank you for using System Design Tutor!
echo For detailed guide, see: TRAINING_GUIDE.md
echo.
exit /b 0
