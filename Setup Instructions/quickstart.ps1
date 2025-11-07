# Quick Start Script for Dynamic Kafka Streaming
# Run this after setting up the database

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Dynamic Kafka Streaming - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (!(Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
    Write-Host ""
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1

# Check if requirements are installed
Write-Host "Installing/Updating dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "✓ Dependencies installed" -ForegroundColor Green
Write-Host ""

# Check if Docker is running
Write-Host "Checking Docker status..." -ForegroundColor Yellow
$dockerRunning = docker ps 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Docker is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again." -ForegroundColor Red
    exit 1
}
Write-Host "✓ Docker is running" -ForegroundColor Green
Write-Host ""

# Check if Kafka containers are running
Write-Host "Checking Kafka containers..." -ForegroundColor Yellow
$kafkaContainer = docker ps --filter "name=kafka" --format "{{.Names}}"
$zookeeperContainer = docker ps --filter "name=zookeeper" --format "{{.Names}}"

if (!$kafkaContainer -or !$zookeeperContainer) {
    Write-Host "Starting Kafka containers..." -ForegroundColor Yellow
    docker-compose up -d
    Start-Sleep -Seconds 10
    Write-Host "✓ Kafka containers started" -ForegroundColor Green
} else {
    Write-Host "✓ Kafka containers already running" -ForegroundColor Green
}
Write-Host ""

# Display next steps
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete! Next Steps:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Start Backend (Terminal 1):" -ForegroundColor Yellow
Write-Host "   python backend.py" -ForegroundColor White
Write-Host ""
Write-Host "2. Start Frontend (Terminal 2):" -ForegroundColor Yellow
Write-Host "   streamlit run frontend.py" -ForegroundColor White
Write-Host ""
Write-Host "3. Access Application:" -ForegroundColor Yellow
Write-Host "   Frontend: http://localhost:8501" -ForegroundColor White
Write-Host "   Backend API: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "4. Login Credentials:" -ForegroundColor Yellow
Write-Host "   Admin: username=admin, password=admin123" -ForegroundColor White
Write-Host "   User:  username=user1, password=user123" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Ready to start! 🚀" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
