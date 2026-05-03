import pandas as pd
import numpy as np
import pickle
from train_random_forest import RandomForestTransactionModel

def load_and_predict(model_file='random_forest_model.pkl', sample_data=None):
    """
    Load trained model and make predictions
    
    Args:
        model_file: Path to saved model
        sample_data: List of dictionaries with transaction features
    """
    print("Loading trained model...")
    model = RandomForestTransactionModel()
    model.load_model(model_file)
    
    # Example prediction if no sample data provided
    if sample_data is None:
        print("\nNo sample data provided. Using example transactions...")
        sample_data = [
            {
                'TransactionAmount': 250.50,
                'TransactionType': 'Debit',
                'Location': 'New York',
                'DeviceID': 'D000100',
                'MerchantID': 'M001',
                'Channel': 'Online',
                'CustomerAge': 35,
                'CustomerOccupation': 'Engineer',
                'TransactionDuration': 100,
                'LoginAttempts': 1,
                'AccountBalance': 5000.00
            },
            {
                'TransactionAmount': 50.00,
                'TransactionType': 'Credit',
                'Location': 'Los Angeles',
                'DeviceID': 'D000200',
                'MerchantID': 'M002',
                'Channel': 'ATM',
                'CustomerAge': 45,
                'CustomerOccupation': 'Doctor',
                'TransactionDuration': 50,
                'LoginAttempts': 1,
                'AccountBalance': 8000.00
            }
        ]
    
    # Convert to DataFrame
    df_sample = pd.DataFrame(sample_data)
    
    # Encode categorical variables using trained encoders
    from sklearn.preprocessing import LabelEncoder
    
    categorical_cols = df_sample.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if col in model.label_encoders:
            df_sample[col] = model.label_encoders[col].transform(df_sample[col])
    
    # Make predictions
    predictions = model.predict(df_sample)
    predictions_proba = model.predict_proba(df_sample)
    
    # Decode predictions
    target_encoder = model.label_encoders['target']
    predictions_decoded = target_encoder.inverse_transform(predictions)
    
    print("\nPredictions:")
    print("="*60)
    for i, (pred, proba) in enumerate(zip(predictions_decoded, predictions_proba)):
        print(f"\nSample {i+1}:")
        print(f"  Predicted Class: {pred}")
        print(f"  Confidence: {max(proba)*100:.2f}%")
        for class_idx, class_name in enumerate(target_encoder.classes_):
            print(f"  Probability ({class_name}): {proba[class_idx]:.4f}")
    
    return predictions_decoded, predictions_proba

if __name__ == "__main__":
    predictions, probabilities = load_and_predict()
