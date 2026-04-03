# Audio Deepfake Detection Dataset Builder - GitHub Upload Script (PowerShell)
# This script uploads the project to GitHub

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "GitHub Upload Script (PowerShell)" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
try {
    $gitVersion = git --version
    Write-Host "Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Git is not installed. Please install Git first." -ForegroundColor Red
    Write-Host "Download from: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 1: Initializing Git repository..." -ForegroundColor Yellow
git init

Write-Host ""
Write-Host "Step 2: Adding files..." -ForegroundColor Yellow
git add .

Write-Host ""
Write-Host "Step 3: Committing changes..." -ForegroundColor Yellow
git commit -m "Initial commit: Audio Deepfake Detection Dataset Builder"

Write-Host ""
Write-Host "Step 4: Setting main branch..." -ForegroundColor Yellow
git branch -M main

Write-Host ""
Write-Host "Step 5: Adding remote repository..." -ForegroundColor Yellow
try {
    git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git
} catch {
    Write-Host "Remote 'origin' already exists. Removing and re-adding..." -ForegroundColor Yellow
    git remote remove origin
    git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git
}

Write-Host ""
Write-Host "Step 6: Pushing to GitHub..." -ForegroundColor Yellow
git push -u origin main

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "Upload Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Visit: https://github.com/tanuj-cmd-15/audio_processing" -ForegroundColor Cyan
Write-Host ""
