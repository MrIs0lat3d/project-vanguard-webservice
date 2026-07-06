from flask import Flask, request, jsonify
from flask_cors import CORS
import time

app = Flask(__name__)
CORS(app)

commands = {}

@app.route('/', methods=['GET', 'POST'])
def handle():
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        action = data.get('action')
        script = data.get('script')
        if username and action:
            commands[username] = {'action': action, 'script': script}
            print(f"[POST] {username} -> {action}")
            return jsonify({'success': True})
        return jsonify({'error': 'Missing data'}), 400
    
    else:
        username = request.args.get('username')
        if not username:
            return jsonify({'error': 'Missing username'}), 400
        if username in commands:
            cmd = commands[username]
            del commands[username]
            print(f"[GET] {username} -> {cmd['action']}")
            return jsonify(cmd)
        return jsonify({'action': 'idle'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
