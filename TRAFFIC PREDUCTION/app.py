from flask import Flask, render_template, request, jsonify
from datetime import datetime
import logging
from services import TrafficService
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize service globally
try:
    traffic_service = TrafficService()
except Exception as e:
    logger.critical(f"App failed to start due to service error: {e}")
    # In a real app we might exit here, but we'll let Flask start to show errors

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        source = request.form.get("source")
        destination = request.form.get("destination")
        date = request.form.get("date")
        time_str = request.form.get("time") 
        
        # Validation
        if not all([source, destination, date, time_str]):
            return jsonify({"error": "Missing required fields"}), 400
            
        if source == destination:
            return jsonify({"error": "Source and destination cannot be the same"}), 400

        dt = datetime.strptime(date, "%Y-%m-%d")
        day = dt.weekday() + 1
        hour = int(time_str.split(":")[0])
        
        logger.info(f"Predicting traffic for {source} to {destination} at {hour}:00 on day {day}")
        
        vehicles_predicted, traffic_level = traffic_service.predict_traffic(source, destination, hour, day)

        return jsonify({
            "vehicles": vehicles_predicted,
            "level": traffic_level,
            "hour": hour
        })
    except ValueError as ve:
        logger.warning(f"Validation Error in /predict: {ve}")
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        logger.error(f"Internal Error in /predict: {e}")
        return jsonify({"error": "Internal server error during prediction"}), 500

@app.route("/predict_day_graph", methods=["POST"])
def predict_day_graph():
    try:
        source = request.form.get("source")
        destination = request.form.get("destination")
        date = request.form.get("date")

        if not all([source, destination, date]):
             return jsonify({"error": "Missing required fields"}), 400

        dt = datetime.strptime(date, "%Y-%m-%d")
        day = dt.weekday() + 1
        
        hours, predictions = traffic_service.predict_24_hours(source, destination, day)

        return jsonify({
            "hours": hours,
            "traffic": predictions
        })
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        logger.error(f"Internal Error in /predict_day_graph: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/past_data", methods=["POST"])
def past_data():
    try:
        source = request.form.get("source")
        destination = request.form.get("destination")
        
        if not all([source, destination]):
            return jsonify({"error": "Missing required fields"}), 400
            
        data = traffic_service.get_historical_data(source, destination)
        return jsonify(data)
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 404
    except Exception as e:
        logger.error(f"Internal Error in /past_data: {e}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("FLASK_PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "t")
    
    logger.info(f"Starting Traffic Prediction App on port {port} (Debug: {debug})")
    app.run(debug=debug, port=port)
    if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)