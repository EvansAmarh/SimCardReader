from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///temperature_data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class TemperatureRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    temperature = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'temperature': self.temperature,
            'timestamp': self.timestamp.isoformat()
        }

# <<< Fix: explicitly push app context to create tables
with app.app_context():
    db.create_all()

# Your routes below (POST, GET, health check)...

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'OK'}), 200

@app.route('/api/temperature', methods=['POST'])
def receive_temperature():
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    data = request.get_json()

    temperature = data.get('temperature')
    if temperature is None:
        return jsonify({'error': 'Missing "temperature" field'}), 400

    timestamp_str = data.get('timestamp')
    if timestamp_str:
        try:
            timestamp = datetime.fromisoformat(timestamp_str)
        except ValueError:
            return jsonify({'error': 'Invalid timestamp format, must be ISO8601'}), 400
    else:
        timestamp = datetime.utcnow()

    new_record = TemperatureRecord(temperature=temperature, timestamp=timestamp)
    db.session.add(new_record)
    db.session.commit()

    return jsonify({'message': 'Temperature data received', 'data': new_record.to_dict()}), 201

@app.route('/api/temperature', methods=['GET'])
def get_temperatures():
    try:
        limit = int(request.args.get('limit', 10))
    except ValueError:
        limit = 10

    records = TemperatureRecord.query.order_by(TemperatureRecord.timestamp.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in records]), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
