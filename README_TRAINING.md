# Random Forest Training Script for EV Battery Health Data

## Overview
This project implements a Random Forest classifier to predict electric vehicle battery health status based on battery operational metrics. The model categorizes battery health as either **Healthy** (>75%), **Moderate** (50-75%), or **Unhealthy** (<50%).

## Files
- `train_random_forest.py` - Main training script with RandomForestBatteryModel class
- `predict.py` - Inference script to make predictions using trained model
- `requirements.txt` - Python dependencies
- `ev_battery_health_data.csv` - Training dataset
- `random_forest_model.pkl` - Saved trained model (generated after training)
- `feature_importance.png` - Feature importance visualization (generated after training)
- `confusion_matrix.png` - Confusion matrix heatmap (generated after training)

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Training the Model

Run the training script:
```bash
python train_random_forest.py
```

This will:
- Load and explore the EV battery health CSV data
- Preprocess and clean the data
- Create battery health categories (Healthy/Moderate/Unhealthy)
- Split data into train/test sets (80/20)
- Train a Random Forest model with 100 trees
- Evaluate model performance with detailed metrics
- Display feature importance
- Generate visualizations
- Save the trained model

**Output:**
- Console output with detailed metrics
- `random_forest_model.pkl` - Trained model file
- `feature_importance.png` - Bar plot of important features
- `confusion_matrix.png` - Heatmap of confusion matrix

### 2. Using the Model Class Directly

```python
from train_random_forest import RandomForestBatteryModel

# Initialize
model = RandomForestBatteryModel()

# Load data
model.load_data('ev_battery_health_data.csv')

# Preprocess
X, y = model.preprocess_data(target_column='battery_health_%')
model.split_data(X, y)

# Train
model.train_model(n_estimators=100, max_depth=20)

# Evaluate
accuracy = model.evaluate_model()
print(f"Model Accuracy: {accuracy*100:.2f}%")

# Feature importance
model.feature_importance(top_n=10)

# Visualizations
model.plot_confusion_matrix()

# Save
model.save_model()
```

## Model Configuration

### Random Forest Parameters
- `n_estimators`: 100 (number of trees)
- `max_depth`: 20 (maximum tree depth)
- `min_samples_split`: 5
- `min_samples_leaf`: 2
- `random_state`: 42 (for reproducibility)

### Data Split
- Training set: 80%
- Test set: 20%
- Stratified split to maintain class distribution

### Battery Health Categories
- **Healthy**: Battery health > 75%
- **Moderate**: Battery health between 50-75%
- **Unhealthy**: Battery health < 50%

## Features Used

The model uses these operational metrics to predict battery health:

1. **total_distance_km** - Total distance traveled by the vehicle
2. **average_trip_speed_kmph** - Average speed during trips
3. **ambient_temperature_C** - Environmental temperature
4. **trip_duration_min** - Average duration of trips
5. **charging_cycles** - Total number of charge/discharge cycles
6. **fast_charging_ratio_%** - Percentage of fast charging usage
7. **average_battery_temperature_C** - Average battery operating temperature

## CSV File Format

Expected columns in the training CSV file:
```
total_distance_km,average_trip_speed_kmph,ambient_temperature_C,trip_duration_min,charging_cycles,fast_charging_ratio_%,average_battery_temperature_C,battery_health_%
15607.06,34.95,35.55,61.05,270,20.82,37.86,75.37
38077.86,33.32,16.46,46.74,685,51.85,26.59,45.0
...
```

## Model Evaluation Metrics
- **Accuracy**: Overall correctness of predictions
- **Precision**: Correctness of positive predictions
- **Recall**: Ability to identify positive cases
- **F1-Score**: Harmonic mean of precision and recall
- **Confusion Matrix**: Breakdown of true/false positives and negatives
- **Cross-validation**: 5-fold cross-validation for robustness

---

# Web Interface - Battery Health Prediction System

## New Features (Web-Based)

### Admin Training Interface
**Route:** `/admin_train`

Admins can now train the Random Forest model directly through the web interface:

1. Navigate to Admin Dashboard
2. Click "🤖 Train Battery Model"
3. Upload a CSV file with battery/transaction data
4. The system will:
   - Validate the CSV file
   - Preprocess the data
   - Train the model
   - Display training accuracy and timestamp
   - Save the trained model as `random_forest_model.pkl`

**Required CSV Columns:**
- `TransactionType` (target variable)
- `TransactionAmount` 
- Other feature columns used for prediction

### User Battery Health Prediction
**Route:** `/battery_prediction`

Users can now check their battery health status:

1. Navigate to User Dashboard
2. Click "🔋 Battery Health"
3. Fill in battery information:
   - Battery Capacity (kWh)
   - Battery Age (Months)
   - Charging Pattern
   - Temperature Range
   - Charge Cycles
   - Usage Type
   - Current Health Status
   - Maintenance Record
4. Click "🔍 Analyze Battery Health"
5. View results:
   - Battery Status (Healthy/Unhealthy)
   - Prediction with confidence level
   - Personalized recommendations
   - Detailed analysis

### Integration in Flask App

#### New Routes Added to Main.py:
```python
/admin_train              # Admin training page
/train_model [POST]       # Handle model training
/battery_prediction       # User prediction page
/predict_battery [POST]   # Handle prediction requests
```

#### New HTML Templates:
- `templates/AdminTrain.html` - Admin training interface
- `templates/BatteryPrediction.html` - User prediction interface

#### Updated Navigation:
- AdminHome.html - Added "🤖 Train Battery Model" link
- UserHome.html - Added "🔋 Battery Health" link

## How to Run

### 1. Start the Flask Application
```bash
python Main.py
```

### 2. Admin - Train the Model
- Create MySQL database and connect (configured in Main.py)
- Login as Admin (credentials: username='admin', password='admin')
- Go to Admin Home → "🤖 Train Battery Model"
- Upload CSV file with battery data
- Model will train and accuracy will display

### 3. User - Check Battery Health
- Login as User with valid credentials
- Go to User Home → "🔋 Battery Health"
- Fill battery information form
- Click "Analyze Battery Health"
- View prediction results with recommendations

## File Structure
```
E-Vehicle Recharge/
├── Main.py                           # Flask app with new routes
├── train_random_forest.py           # Model training script
├── predict.py                        # Standalone prediction script
├── requirements.txt                 # Python dependencies
├── bank_transactions_data.csv       # Training data
├── random_forest_model.pkl          # Trained model (generated)
├── templates/
│   ├── AdminHome.html               # Updated with training link
│   ├── UserHome.html                # Updated with prediction link
│   ├── AdminTrain.html              # NEW - Admin training interface
│   ├── BatteryPrediction.html       # NEW - User prediction interface
│   └── ... (other templates)
├── static/
│   ├── css/
│   ├── js/
│   └── images/
└── uploads/                         # Directory for uploaded CSV files
```

## API Endpoint Details

### POST /train_model
Trains a new Random Forest model from uploaded CSV file

**Parameters:**
- `file`: CSV file upload (multipart/form-data)

**Response:**
- Success: Displays training accuracy and timestamp
- Error: Shows error message

**Expected CSV Format:**
```
TransactionID,AccountID,TransactionType,TransactionAmount,Location,...
```

### POST /predict_battery
Makes a battery health prediction based on user input

**Parameters (form data):**
- `TransactionAmount`: Battery capacity in kWh
- `TransactionLocation`: Battery age in months
- `MerchantCategory`: Charging pattern
- `DeviceType`: Temperature range
- `TransactionTime`: Number of charge cycles
- `DeviceUsageType`: Usage type
- `TransactionStatus`: Current health status
- `TransactionChannel`: Maintenance record

**Response:**
- `status`: Battery status (Healthy/Unhealthy)
- `prediction`: Prediction label
- `confidence`: Confidence percentage
- `recommendation`: Actionable recommendation
- `input_data`: Summary of input parameters

## Error Handling

The system includes robust error handling for:
- Missing or invalid CSV files
- Missing required columns in CSV
- Model not trained yet
- Invalid user input
- File upload errors
- Prediction errors

## Performance Notes

- Initial training may take 30-60 seconds depending on CSV file size
- Predictions are instant once model is trained
- Model accuracy displayed after training
- Confidence level shows prediction reliability

## Security Considerations

- File uploads limited to 50MB
- CSV files validated before processing
- Only authenticated admins can train
- Only authenticated users can make predictions
- Session-based authentication required

## Performance Tips

1. **Improve accuracy:**
   - Increase `n_estimators` (more trees)
   - Adjust `max_depth`
   - Tune `min_samples_split` and `min_samples_leaf`

2. **Prevent overfitting:**
   - Decrease `max_depth`
   - Increase `min_samples_split`
   - Use more training data

3. **Handle class imbalance:**
   - Adjust class weights
   - Use stratified sampling
   - Try different evaluation metrics

## Troubleshooting

**Missing columns error:**
- Ensure CSV file has all required columns
- Check column names match exactly

**ImportError for packages:**
- Run `pip install -r requirements.txt`
- Verify Python version (3.8+)

**Model file not found:**
- Ensure `train_random_forest.py` was run first
- Check file permissions

## Example Output

```
==================================================
RANDOM FOREST TRAINING PIPELINE
==================================================

Loading data from bank_transactions_data.csv...
Data shape: (10000, 16)

==================================================
DATA EXPLORATION
==================================================

==================================================
DATA PREPROCESSING
==================================================

Encoded categorical variables...

==================================================
MODEL TRAINING
==================================================

Training Random Forest with 100 estimators...
Model training completed!

==================================================
MODEL EVALUATION
==================================================

Accuracy:  0.8925
Precision: 0.8920
Recall:    0.8925
F1-Score:  0.8922
ROC-AUC:   0.9450

==================================================
FEATURE IMPORTANCE
==================================================

Top 15 Important Features:
         feature  importance
0  TransactionAmount    0.245
1  AccountBalance      0.189
2  CustomerAge        0.145
...
```

## Requirements
- Python 3.8+
- scikit-learn >= 1.0.0
- pandas >= 1.3.0
- numpy >= 1.21.0
- matplotlib >= 3.5.0
- seaborn >= 0.11.0

## License
This project is provided as-is for educational and training purposes.

## Contact
For issues or questions, please check the script documentation and comments.
