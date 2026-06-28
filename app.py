import os
from flask import Flask, render_template_string, request, jsonify, send_file
from gtts import gTTS

app = Flask(__name__)

# Ensure an audio directory exists to store generated files
AUDIO_DIR = os.path.join(os.getcwd(), 'static', 'audio')
os.makedirs(AUDIO_DIR, exist_ok=True)

# Embedded Frontend Template (HTML, CSS, JS)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QGenii - AI Text to Speech Converter</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f4f7f6;
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            width: 100%;
            max-width: 500px;
            box-sizing: border-box;
        }
        h1 {
            color: #003366;
            margin-top: 0;
            text-align: center;
        }
        h3 {
            color: #00a896;
            text-align: center;
            margin-bottom: 25px;
        }
        label {
            font-weight: bold;
            display: block;
            margin-bottom: 8px;
            color: #333;
        }
        textarea {
            width: 100%;
            height: 120px;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 6px;
            resize: none;
            box-sizing: border-box;
            font-size: 14px;
        }
        .settings {
            display: flex;
            gap: 15px;
            margin: 15px 0;
        }
        .settings div {
            flex: 1;
        }
        select {
            width: 100%;
            padding: 8px;
            border: 1px solid #ccc;
            border-radius: 6px;
        }
        button {
            width: 100%;
            background-color: #00a896;
            color: white;
            border: none;
            padding: 12px;
            font-size: 16px;
            font-weight: bold;
            border-radius: 6px;
            cursor: pointer;
            transition: background 0.3s;
        }
        button:hover {
            background-color: #008f80;
        }
        .audio-player {
            margin-top: 25px;
            display: none;
            text-align: center;
        }
        audio {
            width: 100%;
            margin-bottom: 15px;
        }
        .download-btn {
            display: inline-block;
            background-color: #003366;
            color: white;
            text-decoration: none;
            padding: 8px 20px;
            border-radius: 6px;
            font-weight: bold;
            font-size: 14px;
        }
    </style>
</head>
<body>

<div class="container">
    <h1>QGenii</h1>
    <h3>AI Text-to-Speech Converter</h3>
    
    <label for="text-input">Enter Text:</label>
    <textarea id="text-input" placeholder="Type your text here to convert to speech..."></textarea>
    
    <div class="settings">
        <div>
            <label for="language">Language:</label>
            <select id="language">
                <option value="en">English (US)</option>
                <option value="es">Spanish</option>
                <option value="fr">French</option>
                <option value="de">German</option>
                <option value="hi">Hindi</option>
            </select>
        </div>
        <div>
            <label for="speed">Speed:</label>
            <select id="speed">
                <option value="false">Normal</option>
                <option value="true">Slow</option>
            </select>
        </div>
    </div>
    
    <button id="convert-btn">Convert to Speech</button>
    
    <div class="audio-player" id="player-container">
        <audio id="audio-control" controls></audio>
        <br>
        <a id="download-link" class="download-btn" href="#" download>Download Audio</a>
    </div>
</div>

<script>
    document.getElementById('convert-btn').addEventListener('click', async () => {
        const text = document.getElementById('text-input').value;
        const lang = document.getElementById('language').value;
        const slow = document.getElementById('speed').value === 'true';
        const button = document.getElementById('convert-btn');

        if (!text.trim()) {
            alert('Please enter some text!');
            return;
        }

        button.innerText = 'Converting...';
        button.disabled = true;

        try {
            const response = await fetch('/convert', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text, lang, slow })
            });
            
            const data = await response.json();
            
            if (data.success) {
                const audioControl = document.getElementById('audio-control');
                const downloadLink = document.getElementById('download-link');
                
                // Append a timestamp to prevent the browser from caching previous audio files
                const audioUrl = `${data.audio_url}?t=${new Date().getTime()}`;
                
                audioControl.src = audioUrl;
                downloadLink.href = audioUrl;
                
                document.getElementById('player-container').style.display = 'block';
                audioControl.play();
            } else {
                alert('Conversion failed: ' + data.error);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred during conversion.');
        } finally {
            button.innerText = 'Convert to Speech';
            button.disabled = false;
        }
    });
</script>

</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/convert', methods=['POST'])
def convert_text():
    try:
        data = request.get_json()
        text = data.get('text', '')
        lang = data.get('lang', 'en')
        slow = data.get('slow', False)
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        # Generate the audio file using gTTS
        tts = gTTS(text=text, lang=lang, slow=slow)
        filename = "output.mp3"
        filepath = os.path.join(AUDIO_DIR, filename)
        tts.save(filepath)
        
        return jsonify({
            'success': True,
            'audio_url': f'/static/audio/{filename}'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Route to serve static audio files manually if built-in serving isn't used
@app.route('/static/audio/<filename>')
def serve_audio(filename):
    return send_file(os.path.join(AUDIO_DIR, filename))

if __name__ == '__main__':
    app.run(debug=True, port=5000)