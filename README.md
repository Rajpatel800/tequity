# Voice Agent - AI-Powered Voice Assistant

A sophisticated voice assistant with AI-powered speech recognition, natural language processing, and text-to-speech capabilities.

## ✨ Features

- **🎤 Voice Recognition**: Advanced speech-to-text using Whisper
- **🧠 AI Processing**: OpenRouter LLM integration for intelligent responses
- **🗣️ Natural Speech**: Azure TTS for human-like voice synthesis
- **🌍 Multi-language**: Support for 13+ languages
- **📄 Context Awareness**: PDF/DOCX/TXT file upload for domain-specific responses
- **💎 Premium UI**: Glass morphism design with animated shine effects

## 🚀 Deploy to Vercel

### Prerequisites
- [Vercel Account](https://vercel.com/signup)
- [Git](https://git-scm.com/) installed
- Your project code

### Deployment Steps

1. **Prepare Your Repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit for Vercel deployment"
   ```

2. **Push to GitHub**
   ```bash
   git remote add origin https://github.com/yourusername/your-repo-name.git
   git push -u origin main
   ```

3. **Deploy on Vercel**
   - Go to [Vercel Dashboard](https://vercel.com/dashboard)
   - Click "New Project"
   - Import your GitHub repository
   - Vercel will automatically detect it's a Python app
   - Click "Deploy"

### Environment Variables

Set these in your Vercel project settings:

```
OPENROUTER_API_KEY=your_openrouter_api_key
AZURE_SPEECH_KEY=your_azure_speech_key
AZURE_SPEECH_REGION=your_azure_region
```

### File Structure for Vercel

```
├── app.py              # Main Flask application
├── vercel.json         # Vercel configuration
├── requirements.txt    # Python dependencies
├── runtime.txt         # Python version
├── templates/          # HTML templates
│   └── index.html     # Main UI
└── hackathon_voice_agent.py  # Core business logic
```

## 🔧 Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py

# Access at http://localhost:5000
```

## 📱 Usage

1. **Setup**: Configure your LLM and language preferences
2. **Upload Context**: Add PDF/DOCX files for domain-specific knowledge
3. **Record**: Click the microphone button and speak
4. **Listen**: AI responds with natural speech

## 🎨 UI Features

- **Glass Morphism**: Transparent, blurred cards with shine effects
- **Responsive Design**: Works on desktop and mobile
- **Animated Elements**: Subtle shine animations for premium feel
- **Dark Theme**: Beautiful gradient background

## 🔒 Security Notes

- API keys are stored as environment variables
- No sensitive data is committed to the repository
- Use `.env` file for local development

## 📄 License

Built with ❤️ for AI Innovation
