import os
from flask import Flask, request, send_from_directory, render_template_string
import qrcode
import io
import base64

UPLOAD_FOLDER = 'uploads'
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

HTML = '''
<!doctype html>
<title>.CIA QR Uploader</title>
<h1>Upload a .cia file</h1>
<form method=post enctype=multipart/form-data>
  <input type=file name=file>
  <input type=submit value=Upload>
</form>
{% if filename %}
  <h2>Direct link:</h2>
  <a href="{{ url }}">{{ url }}</a>
  <h2>QR Code:</h2>
  <img src="data:image/png;base64,{{ qr_code }}">
{% endif %}
<h2>Uploaded Files</h2>
<ul>
  {% for f in files %}
    <li><a href="{{ url_root }}uploads/{{ f }}">{{ f }}</a></li>
  {% endfor %}
</ul>
'''

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    filename = None
    url = None
    qr_code = None

    if request.method == 'POST':
        f = request.files['file']
        if f and f.filename.endswith('.cia'):
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], f.filename))
            filename = f.filename
            url = request.url_root + 'uploads/' + filename
            img = qrcode.make(url)
            buf = io.BytesIO()
            img.save(buf, format='PNG')
            qr_code = base64.b64encode(buf.getvalue()).decode("utf-8")

    files = os.listdir(UPLOAD_FOLDER)
    return render_template_string(HTML, filename=filename, url=url, qr_code=qr_code, files=files, url_root=request.url_root)

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, port=10000)