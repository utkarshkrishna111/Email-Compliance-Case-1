# ============================================================
# setup.ps1 - Email Compliance AI Agent Setup Script
# Windows 11 - PowerShell
# ============================================================

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Email Compliance AI Agent - Environment Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# --- Check Python ---
Write-Host "`n[1/5] Checking Python installation..." -ForegroundColor Yellow
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "ERROR: Python not found. Please install Python 3.10+ from https://python.org" -ForegroundColor Red
    exit 1
}
$pyVersion = python --version
Write-Host "  Found: $pyVersion" -ForegroundColor Green

# --- Create virtual environment ---
Write-Host "`n[2/5] Creating virtual environment..." -ForegroundColor Yellow
if (-Not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "  Virtual environment created." -ForegroundColor Green
} else {
    Write-Host "  Virtual environment already exists." -ForegroundColor Green
}

# --- Activate virtual environment ---
Write-Host "`n[3/5] Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
Write-Host "  Virtual environment activated." -ForegroundColor Green

# --- Install dependencies ---
Write-Host "`n[4/5] Installing Python dependencies..." -ForegroundColor Yellow
pip install --upgrade pip --quiet
pip install `
    openai==1.30.1 `
    langchain==0.2.5 `
    langchain-openai==0.1.13 `
    langchain-community==0.2.5 `
    python-dotenv==1.0.1 `
    pydantic==2.7.4 `
    PyMuPDF==1.24.5 `
    openpyxl==3.1.4 `
    pandas==2.2.2 `
    flask==3.0.3 `
    flask-cors==4.0.1 `
    guardrails-ai==0.5.8 `
    tiktoken==0.7.0 `
    colorlog==6.8.2

Write-Host "  All dependencies installed." -ForegroundColor Green

# --- Set Azure OpenAI environment variables ---
Write-Host "`n[5/5] Configuring Azure OpenAI connection..." -ForegroundColor Yellow

# !! EDIT THESE VALUES !!
$env:AZURE_OPENAI_ENDPOINT   = "https://<YOUR_RESOURCE>.openai.azure.com/"
$env:AZURE_OPENAI_API_KEY    = "<YOUR_API_KEY>"
$env:AZURE_OPENAI_API_VERSION = "2024-02-15-preview"
$env:AZURE_OPENAI_DEPLOYMENT  = "gpt-4o"   # Your deployment name

# Persist for the current session via .env file
@"
AZURE_OPENAI_ENDPOINT=$($env:AZURE_OPENAI_ENDPOINT)
AZURE_OPENAI_API_KEY=$($env:AZURE_OPENAI_API_KEY)
AZURE_OPENAI_API_VERSION=$($env:AZURE_OPENAI_API_VERSION)
AZURE_OPENAI_DEPLOYMENT=$($env:AZURE_OPENAI_DEPLOYMENT)
"@ | Out-File -FilePath ".env" -Encoding utf8

Write-Host "  Azure OpenAI environment variables set." -ForegroundColor Green
Write-Host "  NOTE: Edit the .env file with your actual credentials before running." -ForegroundColor Magenta

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  Setup complete! Run the application with:" -ForegroundColor Cyan
Write-Host "    python main.py" -ForegroundColor White
Write-Host "  Or open ui/dashboard.html in your browser for the GUI." -ForegroundColor White
Write-Host "============================================================" -ForegroundColor Cyan
