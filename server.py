from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import os

app = Flask(__name__)
CORS(app)

commands = {}
COMMAND_EXPIRY_SECONDS = 60

@app.route('/', methods=['GET', 'POST'])
def handle():
    if request.method == 'POST':
        try:
            data = request.json
            if not data:
                return jsonify({'error': 'Invalid JSON'}), 400
            
            username = data.get('username')
            action = data.get('action')
            script = data.get('script')
            
            if not username or not action:
                return jsonify({'error': 'Missing username or action'}), 400
            
            commands[username] = {
                'action': action,
                'script': script,
                'timestamp': time.time()
            }
            
            cleanup_old_commands()
            
            print(f"[POST] {username} -> {action}")
            return jsonify({'success': True, 'stored_for': username})
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    else:
        try:
            username = request.args.get('username')
            if not username:
                return jsonify({'error': 'Missing username'}), 400
            
            cleanup_old_commands()
            
            if username in commands:
                cmd = commands[username]
                del commands[username]
                print(f"[GET] {username} -> {cmd['action']}")
                return jsonify(cmd)
            
            if username == "inject":
                for user, cmd in commands.items():
                    if cmd.get('action') == 'inject':
                        print(f"[GET] inject -> passing through for {user}")
                        return jsonify({
                            'action': 'inject',
                            'username': user,
                            'script': None
                        })
            
            return jsonify({'action': 'idle'})
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500

def cleanup_old_commands():
    current_time = time.time()
    expired = [
        username for username, cmd in commands.items()
        if current_time - cmd.get('timestamp', 0) > COMMAND_EXPIRY_SECONDS
    ]
    for username in expired:
        print(f"[CLEANUP] Removing expired command for {username}")
        del commands[username]
    return len(expired)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'active_commands': len(commands),
        'commands': list(commands.keys())
    })

@app.route('/clear', methods=['POST'])
def clear():
    commands.clear()
    return jsonify({'success': True})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
