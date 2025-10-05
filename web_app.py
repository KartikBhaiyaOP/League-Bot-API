from flask import Flask, render_template, jsonify
from flask_cors import CORS
import database as db

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": ["https://spectorsleague.vercel.app", "http://localhost:3000"]}})

@app.route('/')
def index():
    try:
        teams = db.get_standings()
        groups = db.get_all_groups()
        return render_template('standings.html', teams=teams, groups=groups, selected_group=None)
    except Exception as e:
        return f"Error: {e}", 500

@app.route('/api/standings')
def api_standings():
    try:
        teams = db.get_standings()
        return jsonify([dict(team) for team in teams])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/standings/<group>')
def api_group_standings(group):
    try:
        teams = db.get_standings(group)
        return jsonify([dict(team) for team in teams])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    @app.route('/ping')
    def ping():
        return "OK", 200
    db.init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)