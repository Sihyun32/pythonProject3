# routes.py
import os
import subprocess
from flask import Blueprint, request, redirect, url_for, render_template, send_file

timestamp_bp = Blueprint('timestamp', __name__, url_prefix='/timestamp')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLIP_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'static', 'shorts_output'))
os.makedirs(CLIP_DIR, exist_ok=True)

@timestamp_bp.route('/form')
def timestamp_form():
    return render_template('creator/timestamp/timestamp_form.html')

@timestamp_bp.route('/generate', methods=['POST'])
def shorts_comment():
    url = request.form['youtube_url']
    try:
        for f in os.listdir(CLIP_DIR):
            os.remove(os.path.join(CLIP_DIR, f))
        script = os.path.join(BASE_DIR, 'create_timestamp_shorts.py')
        result = subprocess.run(['python3', script, url],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("stdout:", result.stdout)
        print("stderr:", result.stderr)
        return redirect(url_for('timestamp.shorts_comment_result'))
    except Exception as e:
        return render_template('creator/timestamp/shorts_comment_result.html', error=str(e))

@timestamp_bp.route('/result')
def shorts_comment_result():
    clips = sorted([f for f in os.listdir(CLIP_DIR) if f.endswith('.mp4')])
    timestamp_file = os.path.join(CLIP_DIR, 'timestamps.txt')
    timestamp_map = {}
    if os.path.exists(timestamp_file):
        with open(timestamp_file) as f:
            for line in f:
                fname, start, end = line.strip().split(',')
                timestamp_map[fname] = (start, end)
    videos_info = [{
        'filename': f,
        'timestamps': timestamp_map.get(f, [])
    } for f in clips]
    return render_template('creator/timestamp/shorts_comment_result.html', videos_info=videos_info)

@timestamp_bp.route('/download/<filename>')
def download_file(filename):
    path = os.path.join(CLIP_DIR, filename)
    return send_file(path, as_attachment=True) if os.path.exists(path) else ("File not found", 404)
