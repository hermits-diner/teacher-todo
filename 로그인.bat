@echo off
chcp 949 >nul
cd /d "%~dp0"
title GitHub, Vercel 로그인
echo.
echo  ============================================
echo   GitHub, Vercel 로그인 (한 번만 하면 됩니다)
echo  ============================================
echo.
echo [1/2] GitHub
call gh auth status >nul 2>nul
if not errorlevel 1 goto :ghok
echo   1. 질문이 나오면 Enter
echo   2. 코드는 저절로 복사됩니다. 다시 Enter 를 누르면 브라우저가 열립니다.
echo   3. 브라우저: Continue, 첫 칸을 누르고 Ctrl+V, Continue, Authorize github
echo.
call gh auth login --web --git-protocol https --clipboard
:ghok
call gh auth status >nul 2>nul
if errorlevel 1 (echo   [안 됨] GitHub 로그인이 끝나지 않았습니다. 이 파일을 다시 두 번 클릭하세요.) else (echo   [로그인됨] GitHub)
echo.
echo [2/2] Vercel
set "HF=%~dp0tools\ascii-hostname.cjs"
set "HF=%HF:\=/%"
set "NODE_OPTIONS=--require "%HF%""
call vercel whoami >nul 2>nul
if not errorlevel 1 goto :vok
echo   1. 브라우저가 열리면 화면의 코드가 아래 코드와 같은지 봅니다.
echo   2. 처음이면 Continue with GitHub 로 로그인, 그다음 Allow Access
echo.
call vercel login
:vok
call vercel whoami >nul 2>nul
if errorlevel 1 (echo   [안 됨] Vercel 로그인이 끝나지 않았습니다. 이 파일을 다시 두 번 클릭하세요.) else (echo   [로그인됨] Vercel)
set "NODE_OPTIONS="
echo.
echo  창을 닫고 Claude Code 로 돌아가 "올려 줘"라고 말하면 됩니다.
pause
