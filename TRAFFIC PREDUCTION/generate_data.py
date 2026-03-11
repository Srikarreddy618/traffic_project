import pandas as pd
import random
from datetime import datetime

# Major Hubs functioning as Sources and Destinations
cities = [
    "Hyderabad", "Chennai", "Bangalore", "Mumbai", "Pune", 
    "Vijayawada", "Visakhapatnam", "Warangal", "Nagpur",
    "Delhi", "Kolkata", "Kochi", "Goa", "Trivandrum", "Bhubaneswar", "Ahmedabad"
]

data = []

# Weather categories: 0=Clear, 1=Rain, 2=Fog
# Holidays: 0=No, 1=Yes

# Generate synthetic data for 30 days, every hour for every valid route combination
for source in cities:
    for dest in cities:
        if source == dest:
            continue # Skip same city routing
            
        for day in range(1, 8): # 1 to 7 (Monday to Sunday)
            is_holiday = 1 if day == 7 else random.choices([0, 1], weights=[0.95, 0.05])[0] 
            
            for hour in range(24):
                weather = random.choices([0, 1, 2], weights=[0.7, 0.2, 0.1])[0]
                
                # Base vehicles logic
                # Night is low, Morning/Evening rush hours are high
                if 0 <= hour <= 5:
                    base_v = random.randint(20, 80)
                    base_a = 0
                elif 6 <= hour <= 10:
                    base_v = random.randint(180, 400) # Morning rush
                    base_a = random.choices([0, 1, 2], weights=[0.8, 0.15, 0.05])[0]
                elif 11 <= hour <= 15:
                    base_v = random.randint(120, 220)
                    base_a = random.choices([0, 1], weights=[0.9, 0.1])[0]
                elif 16 <= hour <= 21:
                    base_v = random.randint(200, 450) # Evening rush
                    base_a = random.choices([0, 1, 2, 3], weights=[0.7, 0.2, 0.08, 0.02])[0]
                else:
                    base_v = random.randint(50, 120)
                    base_a = random.choices([0, 1], weights=[0.95, 0.05])[0]
                
                # Weekend adjustment
                if day in [6, 7] or is_holiday == 1:
                    if dest in ["Goa", "Mumbai", "Bangalore"]:
                        # Weekend spikes for tourist/major cities
                        base_v = int(base_v * random.uniform(1.2, 1.5))
                    else:
                        # Weekend drop for other routes
                        base_v = int(base_v * random.uniform(0.7, 0.9))
                    # Slight bump in accidents on weekends late nights
                    if hour > 18:
                        base_a = random.choices([base_a, base_a+1], weights=[0.8, 0.2])[0]
                        
                # Weather adjustments
                if weather == 1: # Rain
                    base_v = int(base_v * 0.8) # Less traffic
                    base_a = base_a + random.choices([0, 1], weights=[0.6, 0.4])[0] # More accidents
                elif weather == 2: # Fog
                    base_v = int(base_v * 0.7) 
                    base_a = base_a + random.choices([0, 1, 2], weights=[0.5, 0.3, 0.2])[0]
                
                # Distance approximation
                if dest in ["Delhi", "Kolkata"] or source in ["Delhi", "Kolkata"]:
                    base_v = int(base_v * 0.4)
                
                data.append([source, dest, hour, day, weather, is_holiday, base_v, base_a])

df = pd.DataFrame(data, columns=["source", "destination", "hour", "day", "weather", "is_holiday", "vehicles", "accidents"])
df.to_csv("traffic.csv", index=False)
print(f"Generated {len(df)} rows of synthetic traffic data.")
