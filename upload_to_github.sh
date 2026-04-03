#!/bin/bash

# Audio Deepfake Detection Dataset Builder - GitHub Upload Script
# This script uploads the project to GitHub

echo "=========================================="
echo "GitHub Upload Script"
echo "=========================================="
echo ""

# Check if git is installed
if ! command -v git &> /dev/null
then
    echo "ERROR: Git is not installed. Please install Git first."
    exit 1
fi

echo "Step 1: Initializing Git repository..."
git init

echo ""
echo "Step 2: Adding files..."
git add .

echo ""
echo "Step 3: Committing changes..."
git commit -m "Initial commit: Audio Deepfake Detection Dataset Builder"

echo ""
echo "Step 4: Setting main branch..."
git branch -M main

echo ""
echo "Step 5: Adding remote repository..."
git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git

echo ""
echo "Step 6: Pushing to GitHub..."
git push -u origin main

echo ""
echo "=========================================="
echo "Upload Complete!"
echo "=========================================="
echo ""
echo "Visit: https://github.com/tanuj-cmd-15/audio_processing"
echo ""
