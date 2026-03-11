import pandas as pd
import joblib
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TrafficService:
    def __init__(self, data_path="traffic.csv", model_path="traffic_model.pkl"):
        try:
            self.data = pd.read_csv(data_path)
            self.model = joblib.load(model_path)
            
            # Setup route categories
            self.data["route"] = self.data["source"] + "-" + self.data["destination"]
            self.data["route"] = self.data["route"].astype("category")
            
            self.route_categories = {i: cat for i, cat in enumerate(self.data["route"].cat.categories)}
            self.inverse_route_categories = {v: k for k, v in self.route_categories.items()}
            logger.info("Successfully loaded Traffic Service ML dependencies")
        except Exception as e:
            logger.error(f"Failed to load Traffic Service dependencies: {e}")
            raise

    def get_traffic_level(self, vehicles):
        """Categorize traffic based on vehicle count predictions"""
        if vehicles < 180:
            return "Low"
        elif vehicles < 250:
            return "Medium"
        else:
            return "High"
            
    def get_route_code(self, source, destination):
        route = f"{source}-{destination}"
        return self.inverse_route_categories.get(route, None)
        
    def get_average_features(self, source, destination):
        """Get the average accidents, weather, and holiday flag for a specific route based on historical data"""
        route_data = self.data[(self.data.source == source) & (self.data.destination == destination)]
        
        accidents = route_data["accidents"].mean() if not route_data.empty else 0
        
        # New robust logic to provide realistic inputs based on the newly added weather/holiday features if they exist
        weather = route_data["weather"].mode()[0] if "weather" in route_data.columns and not route_data.empty else 0
        is_holiday = route_data["is_holiday"].mode()[0] if "is_holiday" in route_data.columns and not route_data.empty else 0
        
        if pd.isna(accidents): accidents = 0
        if pd.isna(weather): weather = 0
        if pd.isna(is_holiday): is_holiday = 0
            
        return accidents, int(weather), int(is_holiday)

    def predict_traffic(self, source, destination, hour, day):
        route_code = self.get_route_code(source, destination)
        if route_code is None:
            raise ValueError(f"Route {source}-{destination} not found.")
            
        accidents, weather, is_holiday = self.get_average_features(source, destination)
        
        # Must match `train_model.py` feature order
        X_pred = pd.DataFrame(
            [[route_code, hour, day, weather, is_holiday, accidents]], 
            columns=["route", "hour", "day", "weather", "is_holiday", "accidents"]
        )
        
        vehicles_predicted = int(self.model.predict(X_pred)[0])
        traffic_level = self.get_traffic_level(vehicles_predicted)
        
        return vehicles_predicted, traffic_level

    def predict_24_hours(self, source, destination, day):
        route_code = self.get_route_code(source, destination)
        if route_code is None:
            raise ValueError(f"Route {source}-{destination} not found.")
            
        accidents, weather, is_holiday = self.get_average_features(source, destination)
        
        hours = list(range(24))
        X_batch = pd.DataFrame(
            [[route_code, h, day, weather, is_holiday, accidents] for h in hours], 
            columns=["route", "hour", "day", "weather", "is_holiday", "accidents"]
        )
        
        preds = self.model.predict(X_batch)
        return hours, [int(p) for p in preds]

    def get_historical_data(self, source, destination):
        route_data = self.data[(self.data.source == source) & (self.data.destination == destination)]
        if route_data.empty:
            raise ValueError(f"No historical data found for {source}-{destination}")
            
        route_data = route_data.sort_values(by="hour")
        
        return {
            "hours": route_data["hour"].tolist(),
            "vehicles": route_data["vehicles"].tolist(),
            "accidents": route_data["accidents"].tolist(),
            "total_records": len(route_data)
        }
