from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import os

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
        
        print(f"[POST] Received: username={username}, action={action}")
        
        if username and action:
            commands[username] = {
                'action': action,
                'script': script,
                'timestamp': time.time()
            }
            print(f"[POST] Stored for {username}: {commands[username]}")
            return jsonify({'success': True, 'stored': True})
        return jsonify({'error': 'Missing data'}), 400
    
    else:
        username = request.args.get('username')
        print(f"[GET] Poll from: {username}")
        
        if not username:
            return jsonify({'error': 'Missing username'}), 400
        
        if username in commands:
            cmd = commands[username]
            del commands[username]
            print(f"[GET] Returning command for {username}: {cmd}")
            return jsonify(cmd)
        
        print(f"[GET] No command for {username}")
        return jsonify({'action': 'idle'})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'commands': len(commands)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
