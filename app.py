import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from ocr_tts import image_to_text, text_to_mp3, ensure_dir

UPLOAD_FOLDER = 'static/uploads'
AUDIO_FOLDER = 'static/audio'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['AUDIO_FOLDER'] = AUDIO_FOLDER
app.secret_key = 'dev-key-change-this'

ensure_dir(UPLOAD_FOLDER)
ensure_dir(AUDIO_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'image' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['image']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            saved_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(saved_path)

            # ADD THESE LINES HERE:
            print('Saved image:', saved_path)
            print('Exists:', os.path.exists(saved_path))
            print('Template image_file:', os.path.join('uploads', filename))

            lang = request.form.get('lang', 'eng')
            psm = int(request.form.get('psm', 3))
            extracted = image_to_text(saved_path, lang=lang, psm=psm)

            audio_path = text_to_mp3(extracted, out_dir=app.config['AUDIO_FOLDER'])

            audio_rel = os.path.relpath(audio_path, start='static').replace("\\", "/") #audio_rel = os.path.relpath(audio_path, start='static')
            return render_template('index.html',
                                   extracted_text=extracted,
                                   audio_file=audio_rel,
                                   image_file=f"uploads/{filename}"  #image_file=os.path.join('uploads', filename)
                                   )
        else:
            flash('File type not allowed. Use png, jpg, jpeg, bmp, tiff.')
            return redirect(request.url)
    return render_template('index.html')

@app.route('/audio/<path:filename>')
def serve_audio(filename):
    return send_from_directory(app.config['AUDIO_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)