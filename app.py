#!/usr/bin/env python3
"""
Web UI for Voice Agent - Pure UI Layer
======================================

This is a clean web interface that imports all business logic from hackathon_voice_agent.py.
The web UI is just a presentation layer - no duplicate business logic.
"""

import os
import sys
import asyncio
import time
import requests
import PyPDF2
from docx import Document
import base64
import traceback
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

# Import all business logic from the terminal version
from hackathon_voice_agent import (
    detect_language, 
    translate_text, 
    process_llm_web_ui,
    extract_text_from_pdf,
    extract_text_from_docx,
    extract_text_from_txt,
    HackathonVoiceAgent
)

app = Flask(__name__)

# Global error handler to return JSON instead of HTML
@app.errorhandler(Exception)
def handle_exception(e):
    print(f"❌ Unhandled exception: {e}")
    import traceback
    traceback.print_exc()
    return jsonify({
        "success": False,
        "message": f"Server error: {str(e)}"
    }), 500

# Set up OpenRouter API key for inbuilt LLM
os.environ["OPENROUTER_API_KEY"] = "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"

# Azure TTS Configuration
AZURE_TTS_KEY = "3v5nh4Wda1YUSXxY4BZ2tcjHr2yoWMR5lVfxJOCsqVcSDfeoXkNGJQQJ99BHACGhslBXJ3w3AAAYACOGbdk7"
AZURE_TTS_REGION = "centralindia"

# Global variables for web UI
llm_type = "inbuilt"
context = "general assistant"
custom_api_url = ""
custom_api_key = ""
custom_model_name = ""
input_language = "auto"
response_language = "auto"
pdf_context = ""

# Global context storage for web UI
context_files = []

# Global conversation storage for web UI
conversations = []

def process_context_file(file):
    """Process context file (PDF, DOCX, or TXT) - using terminal version's functions"""
    try:
        filename = secure_filename(file.filename)
        if not filename:
            return False, "No filename provided"
        
        file_content = ""
        
        # Save file temporarily and use terminal version's functions
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as temp_file:
            file.save(temp_file.name)
            temp_path = temp_file.name
        
        try:
            if filename.lower().endswith('.pdf'):
                print(f"📄 Processing PDF: {filename}")
                file_content = extract_text_from_pdf(temp_path)
            elif filename.lower().endswith('.docx'):
                print(f"📝 Processing DOCX: {filename}")
                file_content = extract_text_from_docx(temp_path)
            elif filename.lower().endswith('.txt'):
                print(f"📃 Processing TXT: {filename}")
                file_content = extract_text_from_txt(temp_path)
            else:
                return False, f"Unsupported file type: {filename}"
        finally:
            # Clean up temp file
            os.unlink(temp_path)
        
        if not file_content or not file_content.strip():
            return False, "No text content extracted from file"
        
        print(f"✅ Extracted {len(file_content)} characters from {filename}")
        return True, file_content
        
    except Exception as e:
        print(f"❌ File processing error: {e}")
        import traceback
        traceback.print_exc()
        return False, str(e)

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/setup', methods=['POST'])
def setup():
    """Setup LLM and context"""
    global llm_type, context, custom_api_url, custom_api_key, custom_model_name
    
    try:
        data = request.get_json()
        llm_type = data.get('llm_type', 'inbuilt')
        context = data.get('context', 'general assistant')
        
        if llm_type == 'custom':
            custom_api_url = data.get('custom_api_url', '')
            custom_api_key = data.get('custom_api_key', '')
            custom_model_name = data.get('custom_model_name', 'custom')
            print(f"✅ Custom LLM setup: url={custom_api_url[:50]}..., key={custom_api_key[:10]}..., model={custom_model_name}")
        else:
            print(f"✅ Inbuilt LLM setup: context={context}")
        
        return jsonify({"success": True, "message": "Setup completed"})
        
    except Exception as e:
        print(f"❌ Setup error: {e}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/upload-context', methods=['POST'])
def upload_context():
    """Upload context file"""
    global pdf_context, context_files
    
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "No file provided"})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "message": "No file selected"})
        
        print(f"📁 Processing file: {file.filename}")
        
        # Process the file using terminal version's function
        success, result = process_context_file(file)
        
        if success:
            # Add to context
            if pdf_context:
                pdf_context += "\n\n--- NEW CONTEXT ---\n\n" + result
            else:
                pdf_context = result
            
            # Track the file
            context_files.append({
                "filename": secure_filename(file.filename),
                "size": len(result),
                "uploaded": time.strftime("%H:%M:%S")
            })
            
            print(f"✅ Context updated with {len(result)} characters from {file.filename}")
            print(f"📊 Total context length: {len(pdf_context)} characters")
            
            return jsonify({
                "success": True,
                "message": f"Context updated with {len(result)} characters",
                "total_chars": len(pdf_context),
                "files_count": len(context_files)
            })
        else:
            print(f"❌ File processing failed: {result}")
            return jsonify({"success": False, "message": f"Failed to process file: {result}"})
            
    except Exception as e:
        print(f"❌ Upload error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/clear-context', methods=['POST'])
def clear_context():
    """Clear all context"""
    global pdf_context, context_files
    
    try:
        pdf_context = ""
        context_files = []
        print("✅ All context cleared successfully!")
        
        return jsonify({
            "success": True,
            "message": "All context cleared successfully"
        })
        
    except Exception as e:
        print(f"❌ Clear context error: {e}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/clear-conversations', methods=['POST'])
def clear_conversations():
    """Clear all conversations"""
    global conversations
    
    try:
        conversations = []
        print("✅ All conversations cleared successfully!")
        
        return jsonify({
            "success": True,
            "message": "All conversations cleared successfully"
        })
        
    except Exception as e:
        print(f"❌ Clear conversations error: {e}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/process-audio', methods=['POST'])
def process_audio():
    """Process audio through the complete pipeline"""
    global llm_type, context, custom_api_url, custom_api_key, custom_model_name
    global input_language, response_language, pdf_context
    
    try:
        print("🎯 Starting Custom Speech → LLM → Azure TTS Pipeline (EXACT SAME as terminal)")
        print("=" * 50)
        
        # Get audio file
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"})
        
        audio_file = request.files['audio']
        print(f"Received audio file: {audio_file.filename}")
        
        # Convert audio to WAV for Whisper
        import tempfile
        import subprocess
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_file:
            temp_file.write(audio_file.read())
            temp_webm = temp_file.name
        
        # Convert to WAV using ffmpeg
        temp_wav = temp_webm.replace('.webm', '.wav')
        try:
            subprocess.run([
                'ffmpeg', '-i', temp_webm, '-acodec', 'pcm_s16le', 
                '-ar', '16000', '-ac', '1', temp_wav, '-y'
            ], check=True, capture_output=True)
            print("Audio converted successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ FFmpeg error: {e}")
            return jsonify({"error": "Failed to convert audio"})
        finally:
            os.unlink(temp_webm)
        
        # Read WAV file
        with open(temp_wav, 'rb') as f:
            audio_data = f.read()
        os.unlink(temp_wav)
        
        # Step 1: Speech to Text (STT) using terminal version's agent
        print("🎤 Converting speech to text...")
        
        # Create a simple agent for STT
        from voice_agent import VoiceAgent
        agent = VoiceAgent()
        
        # Use the agent's speech-to-text function
        transcription = asyncio.run(agent._speech_to_text(audio_data))
        print(f"📝 You said: {transcription}")
        
        if not transcription or transcription.strip() == "":
            return jsonify({"error": "No speech detected"})
        
        # Step 2: Process with LLM using terminal version's function
        print("🧠 Processing with AI...")
        
        # Call the terminal version's LLM processing function
        llm_response = process_llm_web_ui(
            transcription=transcription,
            llm_type=llm_type,
            context=context,
            custom_api_url=custom_api_url,
            custom_api_key=custom_api_key,
            custom_model_name=custom_model_name,
            input_language=input_language,
            response_language=response_language,
            pdf_context=pdf_context
        )
        
        if llm_response.startswith("Error:"):
            return jsonify({"error": llm_response})
        
        print(f"🤖 AI Response: {llm_response}")
        
        # Step 3: Azure TTS using terminal version's function
        print("🎭 Converting to natural speech with Azure TTS...")
        
        # Determine response language for TTS
        if response_language == "auto":
            # Auto-detect from input
            detected_lang, _ = detect_language(transcription)
            tts_language = detected_lang
            print(f"🗣️ Auto-response in main function: Same as input language ({tts_language})")
        else:
            tts_language = response_language
            print(f"🗣️ User preference: {response_language}")
        
        print(f"🎭 Final TTS language: {tts_language}")
        
        # Use the terminal version's Azure TTS function
        agent_instance = HackathonVoiceAgent()
        azure_audio = agent_instance.azure_tts(llm_response, tts_language)
        
        if azure_audio:
            print("✅ Azure TTS successful - playing natural voice!")
            # Convert audio to base64 for web transmission
            audio_base64 = base64.b64encode(azure_audio).decode('utf-8')
            
            # Save conversation
            conversation = {
                "timestamp": time.strftime("%H:%M:%S"),
                "transcription": transcription,
                "response": llm_response,
                "input_language": input_language,
                "response_language": response_language,
                "audio_available": bool(audio_base64),
                "audio_data": audio_base64 if audio_base64 else None
            }
            
            # Add to global conversations list
            conversations.append(conversation)
            
            return jsonify({
                "transcription": transcription,
                "response": llm_response,
                "audio": audio_base64,
                "conversation": conversation
            })
        else:
            print("❌ Azure TTS failed")
            return jsonify({
                "transcription": transcription,
                "response": llm_response,
                "audio": None,
                "error": "TTS failed"
            })
            
    except Exception as e:
        print(f"❌ Pipeline processing error: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)})

@app.route('/api/conversations')
def get_conversations():
    """Get conversation history"""
    # Return the stored conversations
    return jsonify(conversations)

@app.route('/api/context-info')
def get_context_info():
    """Get context information"""
    global pdf_context, context_files
    
    try:
        # Return the exact structure the frontend expects
        return jsonify({
            "success": True,
            "has_context": bool(pdf_context and pdf_context.strip()),
            "context_length": len(pdf_context) if pdf_context else 0,
            "files_count": len(context_files),
            "files": context_files,
            "files_uploaded": context_files,  # Frontend expects this name
            "context_preview": pdf_context[:500] if pdf_context else ""  # Frontend expects this
        })
    except Exception as e:
        print(f"❌ Context info error: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

@app.route('/api/test')
def test():
    """Test endpoint"""
    return jsonify({"message": "Web UI is working!", "status": "success"})

@app.route('/api/test-language-detection')
def test_language_detection():
    """Test language detection using terminal version's function"""
    try:
        test_texts = [
            ("Hello, how are you?", "English"),
            ("नमस्ते, आप कैसे हैं?", "Hindi"),
            ("Hola, ¿cómo estás?", "Spanish"),
            ("Bonjour, comment allez-vous?", "French"),
            ("こんにちは、お元気ですか？", "Japanese"),
            ("你好，你好吗？", "Chinese")
        ]
        
        results = []
        for text, expected in test_texts:
            detected_lang, detected_name = detect_language(text)
            results.append({
                "text": text,
                "expected": expected,
                "detected": detected_name,
                "passed": detected_name == expected
            })
        
        return jsonify({
            "success": True,
            "message": "Language detection test completed using terminal version's function",
            "results": results
        })
        
    except Exception as e:
        print(f"❌ Language detection test error: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

@app.route('/api/test-translation')
def test_translation():
    """Test translation using terminal version's function"""
    try:
        test_cases = [
            ("Hello, how are you?", "hi"),
            ("Good morning", "es"),
            ("Thank you", "fr")
        ]
        
        results = []
        for text, target_lang in test_cases:
            translated = translate_text(text, target_lang)
            results.append({
                "original": text,
                "target_language": target_lang,
                "translated": translated
            })
        
        return jsonify({
            "success": True,
            "message": "Translation test completed using terminal version's function",
            "results": results
        })
        
    except Exception as e:
        print(f"❌ Translation test error: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

# Vercel deployment - app variable must be exposed
# The app variable is already defined above and will be used by Vercel
