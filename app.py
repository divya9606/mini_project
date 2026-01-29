import os
from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
# Database setup
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'app_database.db')
db = SQLAlchemy(app)

# Database Table
class UserData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    last_topic = db.Column(db.String(100), default="Algorithms")
    score = db.Column(db.Integer, default=0)
    badge = db.Column(db.String(50), default="Novice")

with app.app_context():
    db.create_all()
    if not UserData.query.first():
        db.session.add(UserData(score=0))
        db.session.commit()

@app.route('/')
def home():
    user = UserData.query.first()
    return render_template('index.html', user=user)

@app.route('/sync_chat', methods=['POST'])
def sync_chat():
    topic = request.json.get('topic')
    user = UserData.query.first()
    user.last_topic = topic
    db.session.commit()
    return jsonify({"status": "success"})

@app.route('/update_score', methods=['POST'])
def update_score():
    pts = request.json.get('points')
    user = UserData.query.first()
    user.score += pts
    # Badge logic
    if user.score > 500: user.badge = "Annual Trophy 🏆"
    elif user.score > 200: user.badge = "Monthly Star ⭐"
    elif user.score > 50: user.badge = "Weekly Sparkle ✨"
    db.session.commit()
    return jsonify({"new_score": user.score, "badge": user.badge})

if __name__ == '__main__':
    app.run(port=5000, debug=True)