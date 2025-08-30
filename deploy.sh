#!/bin/bash

echo "🚀 Voice Agent Vercel Deployment Script"
echo "======================================"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Check if vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "⚠️  Vercel CLI not found. Installing..."
    npm install -g vercel
fi

echo "📁 Initializing Git repository..."
git init

echo "📝 Adding files to Git..."
git add .

echo "💾 Creating initial commit..."
git commit -m "Initial commit for Vercel deployment"

echo "🔗 Setting up remote origin..."
echo "Please enter your GitHub repository URL:"
read -p "GitHub URL: " github_url

if [ -n "$github_url" ]; then
    git remote add origin "$github_url"
    echo "✅ Remote origin set to: $github_url"
else
    echo "⚠️  No GitHub URL provided. Skipping remote setup."
fi

echo "📤 Pushing to GitHub..."
if git push -u origin main 2>/dev/null; then
    echo "✅ Successfully pushed to GitHub"
else
    echo "⚠️  Could not push to GitHub. You may need to create the repository first."
fi

echo ""
echo "🎯 Next Steps:"
echo "1. Go to https://vercel.com/dashboard"
echo "2. Click 'New Project'"
echo "3. Import your GitHub repository"
echo "4. Set environment variables:"
echo "   - OPENROUTER_API_KEY"
echo "   - AZURE_SPEECH_KEY"
echo "   - AZURE_SPEECH_REGION"
echo "5. Click 'Deploy'"
echo ""
echo "🌐 Your app will be available at: https://your-project.vercel.app"
echo ""
echo "✨ Deployment script completed!"
