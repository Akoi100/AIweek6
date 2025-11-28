# Smart Agriculture IoT System
# AI-Driven Crop Yield Prediction with Sensor Integration

"""
This script simulates a smart agriculture system that:
1. Collects data from IoT sensors (soil, weather, crop health)
2. Processes data with AI to predict crop yields
3. Provides actionable insights for farmers

Author: [Your Name]
Date: November 28, 2025
Course: AI Future Directions
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set random seed
np.random.seed(42)

# ============================================================================
# 1. SENSOR DATA SIMULATION
# ============================================================================

class IoTSensorSimulator:
    """Simulates various agricultural IoT sensors."""
    
    def __init__(self, n_days=365):
        self.n_days = n_days
        self.dates = [datetime.now() - timedelta(days=i) for i in range(n_days)][::-1]
    
    def generate_soil_moisture(self):
        """Soil moisture sensor (0-100%)"""
        # Base pattern with seasonal variation
        base = 50 + 20 * np.sin(np.linspace(0, 4*np.pi, self.n_days))
        noise = np.random.normal(0, 5, self.n_days)
        return np.clip(base + noise, 0, 100)
    
    def generate_temperature(self):
        """Temperature sensor (°C)"""
        # Seasonal temperature variation
        base = 25 + 10 * np.sin(np.linspace(0, 4*np.pi, self.n_days))
        noise = np.random.normal(0, 2, self.n_days)
        return base + noise
    
    def generate_humidity(self):
        """Humidity sensor (%)"""
        base = 60 + 15 * np.sin(np.linspace(0, 4*np.pi, self.n_days) + np.pi/4)
        noise = np.random.normal(0, 5, self.n_days)
        return np.clip(base + noise, 0, 100)
    
    def generate_rainfall(self):
        """Rainfall sensor (mm/day)"""
        # Sporadic rainfall events
        rainfall = np.zeros(self.n_days)
        rain_days = np.random.choice(self.n_days, size=int(self.n_days * 0.3), replace=False)
        rainfall[rain_days] = np.random.gamma(2, 5, len(rain_days))
        return rainfall
    
    def generate_soil_ph(self):
        """Soil pH sensor (4-9)"""
        base = 6.5 + 0.5 * np.sin(np.linspace(0, 2*np.pi, self.n_days))
        noise = np.random.normal(0, 0.2, self.n_days)
        return np.clip(base + noise, 4, 9)
    
    def generate_soil_nutrients(self):
        """NPK sensor (mg/kg)"""
        nitrogen = 50 + np.random.normal(0, 10, self.n_days)
        phosphorus = 30 + np.random.normal(0, 5, self.n_days)
        potassium = 40 + np.random.normal(0, 8, self.n_days)
        return nitrogen, phosphorus, potassium
    
    def generate_light_intensity(self):
        """Light sensor (lux)"""
        # Day/night cycle with seasonal variation
        base = 50000 + 20000 * np.sin(np.linspace(0, 4*np.pi, self.n_days))
        noise = np.random.normal(0, 5000, self.n_days)
        return np.clip(base + noise, 0, 100000)
    
    def generate_dataset(self):
        """Generate complete sensor dataset."""
        nitrogen, phosphorus, potassium = self.generate_soil_nutrients()
        
        data = {
            'date': self.dates,
            'soil_moisture': self.generate_soil_moisture(),
            'temperature': self.generate_temperature(),
            'humidity': self.generate_humidity(),
            'rainfall': self.generate_rainfall(),
            'soil_ph': self.generate_soil_ph(),
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'light_intensity': self.generate_light_intensity()
        }
        
        df = pd.DataFrame(data)
        
        # Calculate crop yield based on sensor data (synthetic target variable)
        df['crop_yield'] = (
            0.3 * (df['soil_moisture'] / 100) +
            0.2 * (1 - abs(df['temperature'] - 25) / 25) +
            0.15 * (df['humidity'] / 100) +
            0.1 * (df['rainfall'] / 50).clip(0, 1) +
            0.1 * (1 - abs(df['soil_ph'] - 6.5) / 2.5) +
            0.05 * (df['nitrogen'] / 100) +
            0.05 * (df['phosphorus'] / 50) +
            0.05 * (df['potassium'] / 80) +
            np.random.normal(0, 0.05, len(df))
        ) * 100  # Scale to 0-100 tons/hectare
        
        return df


# ============================================================================
# 2. DATA VISUALIZATION
# ============================================================================

def visualize_sensor_data(df):
    """Visualize sensor readings over time."""
    fig, axes = plt.subplots(3, 3, figsize=(18, 12))
    fig.suptitle('IoT Sensor Data - Smart Agriculture System', fontsize=16, fontweight='bold')
    
    sensors = [
        ('soil_moisture', 'Soil Moisture (%)', 'blue'),
        ('temperature', 'Temperature (°C)', 'red'),
        ('humidity', 'Humidity (%)', 'green'),
        ('rainfall', 'Rainfall (mm/day)', 'cyan'),
        ('soil_ph', 'Soil pH', 'purple'),
        ('nitrogen', 'Nitrogen (mg/kg)', 'orange'),
        ('phosphorus', 'Phosphorus (mg/kg)', 'brown'),
        ('potassium', 'Potassium (mg/kg)', 'pink'),
        ('crop_yield', 'Crop Yield (tons/ha)', 'darkgreen')
    ]
    
    for idx, (col, title, color) in enumerate(sensors):
        ax = axes[idx // 3, idx % 3]
        ax.plot(df['date'], df[col], color=color, linewidth=1.5, alpha=0.7)
        ax.set_title(title, fontweight='bold')
        ax.set_xlabel('Date')
        ax.grid(alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('sensor_data_visualization.png', dpi=300, bbox_inches='tight')
    print("✓ Sensor data visualization saved")
    plt.show()


# ============================================================================
# 3. AI MODEL FOR CROP YIELD PREDICTION
# ============================================================================

def train_yield_prediction_model(df):
    """Train Random Forest model to predict crop yields."""
    print("\n" + "="*70)
    print("TRAINING AI MODEL FOR CROP YIELD PREDICTION")
    print("="*70)
    
    # Features and target
    feature_cols = ['soil_moisture', 'temperature', 'humidity', 'rainfall',
                   'soil_ph', 'nitrogen', 'phosphorus', 'potassium', 'light_intensity']
    X = df[feature_cols]
    y = df['crop_yield']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Train Random Forest
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    
    print("\nTraining model...")
    model.fit(X_train, y_train)
    
    # Predictions
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    # Metrics
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)
    test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
    test_mae = mean_absolute_error(y_test, y_pred_test)
    
    print("\n" + "="*70)
    print("MODEL PERFORMANCE")
    print("="*70)
    print(f"Training R² Score:   {train_r2:.4f}")
    print(f"Test R² Score:       {test_r2:.4f}")
    print(f"Test RMSE:           {test_rmse:.4f} tons/ha")
    print(f"Test MAE:            {test_mae:.4f} tons/ha")
    print("="*70)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nFeature Importance:")
    for _, row in feature_importance.iterrows():
        print(f"  {row['feature']:20s}: {row['importance']:.4f}")
    
    # Visualize predictions
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    plt.scatter(y_test, y_pred_test, alpha=0.5)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    plt.xlabel('Actual Yield (tons/ha)')
    plt.ylabel('Predicted Yield (tons/ha)')
    plt.title(f'Predictions vs Actual (R² = {test_r2:.3f})')
    plt.grid(alpha=0.3)
    
    plt.subplot(1, 2, 2)
    plt.barh(feature_importance['feature'], feature_importance['importance'])
    plt.xlabel('Importance Score')
    plt.title('Feature Importance')
    plt.tight_layout()
    
    plt.savefig('model_performance.png', dpi=300, bbox_inches='tight')
    print("\n✓ Model performance visualization saved")
    plt.show()
    
    return model, feature_cols


# ============================================================================
# 4. REAL-TIME PREDICTION SYSTEM
# ============================================================================

def predict_crop_yield(model, feature_cols, sensor_data):
    """Make real-time crop yield prediction."""
    features = pd.DataFrame([sensor_data])[feature_cols]
    prediction = model.predict(features)[0]
    return prediction


def generate_recommendations(sensor_data, prediction):
    """Generate actionable recommendations based on sensor data."""
    recommendations = []
    
    if sensor_data['soil_moisture'] < 40:
        recommendations.append("⚠ LOW SOIL MOISTURE: Increase irrigation")
    elif sensor_data['soil_moisture'] > 80:
        recommendations.append("⚠ HIGH SOIL MOISTURE: Reduce irrigation to prevent root rot")
    
    if sensor_data['temperature'] > 35:
        recommendations.append("⚠ HIGH TEMPERATURE: Consider shade nets or cooling systems")
    elif sensor_data['temperature'] < 15:
        recommendations.append("⚠ LOW TEMPERATURE: Risk of frost damage, consider protection")
    
    if sensor_data['soil_ph'] < 5.5:
        recommendations.append("⚠ ACIDIC SOIL: Add lime to increase pH")
    elif sensor_data['soil_ph'] > 7.5:
        recommendations.append("⚠ ALKALINE SOIL: Add sulfur to decrease pH")
    
    if sensor_data['nitrogen'] < 30:
        recommendations.append("⚠ LOW NITROGEN: Apply nitrogen fertilizer")
    
    if sensor_data['phosphorus'] < 20:
        recommendations.append("⚠ LOW PHOSPHORUS: Apply phosphate fertilizer")
    
    if sensor_data['potassium'] < 30:
        recommendations.append("⚠ LOW POTASSIUM: Apply potassium fertilizer")
    
    if not recommendations:
        recommendations.append("✓ All parameters optimal - maintain current practices")
    
    return recommendations


# ============================================================================
# 5. MAIN EXECUTION
# ============================================================================

def main():
    print("="*70)
    print("SMART AGRICULTURE IoT SYSTEM")
    print("AI-Driven Crop Yield Prediction")
    print("="*70)
    
    # Step 1: Generate sensor data
    print("\n[1] Simulating IoT sensor data...")
    simulator = IoTSensorSimulator(n_days=365)
    df = simulator.generate_dataset()
    print(f"✓ Generated {len(df)} days of sensor data")
    
    # Step 2: Visualize data
    print("\n[2] Visualizing sensor data...")
    visualize_sensor_data(df)
    
    # Step 3: Train AI model
    model, feature_cols = train_yield_prediction_model(df)
    
    # Step 4: Real-time prediction demo
    print("\n" + "="*70)
    print("REAL-TIME PREDICTION DEMO")
    print("="*70)
    
    # Simulate current sensor readings
    current_readings = {
        'soil_moisture': 55.0,
        'temperature': 28.0,
        'humidity': 65.0,
        'rainfall': 5.0,
        'soil_ph': 6.8,
        'nitrogen': 45.0,
        'phosphorus': 28.0,
        'potassium': 38.0,
        'light_intensity': 55000.0
    }
    
    print("\nCurrent Sensor Readings:")
    for sensor, value in current_readings.items():
        print(f"  {sensor:20s}: {value:.2f}")
    
    # Predict yield
    predicted_yield = predict_crop_yield(model, feature_cols, current_readings)
    print(f"\n🌾 Predicted Crop Yield: {predicted_yield:.2f} tons/hectare")
    
    # Generate recommendations
    recommendations = generate_recommendations(current_readings, predicted_yield)
    print("\n📋 Recommendations:")
    for rec in recommendations:
        print(f"  {rec}")
    
    print("\n" + "="*70)
    print("SYSTEM READY FOR DEPLOYMENT")
    print("="*70)


if __name__ == "__main__":
    main()
