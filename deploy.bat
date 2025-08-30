@echo off
echo 🚀 Voice Agent Vercel Deployment Script
echo ======================================

echo 📁 Initializing Git repository...
git init

echo 📝 Adding files to Git...
git add .

echo 💾 Creating initial commit...
git commit -m "Initial commit for Vercel deployment"

echo.
echo 🎯 Next Steps:
echo 1. Go to https://vercel.com/dashboard
echo 2. Click 'New Project'
echo 3. Import your GitHub repository
echo 4. Set environment variables:
echo    - OPENROUTER_API_KEY
echo    - AZURE_SPEECH_KEY
echo    - AZURE_SPEECH_REGION
echo 5. Click 'Deploy'
echo.
echo 🌐 Your app will be available at: https://your-project.vercel.app
echo.
echo ✨ Deployment script completed!
pause
