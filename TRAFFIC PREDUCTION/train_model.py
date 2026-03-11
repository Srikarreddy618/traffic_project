import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
import joblib

data = pd.read_csv("traffic.csv")

data["route"] = data["source"]+"-"+data["destination"]
data["route"] = data["route"].astype("category").cat.codes

X = data[["route", "hour", "day", "weather", "is_holiday", "accidents"]]
y = data["vehicles"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Using optimized parameters to avoid long grid search times but improving over default
model = RandomForestRegressor(n_estimators=100, max_depth=15, min_samples_split=5, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"Model R2 Score: {r2_score(y_test, y_pred):.4f}")
print(f"Model MAE: {mean_absolute_error(y_test, y_pred):.2f}")

joblib.dump(model,"traffic_model.pkl")
print("Model Ready")