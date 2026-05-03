import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                            f1_score, confusion_matrix, classification_report, 
                            roc_auc_score, roc_curve)
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
CSV_FILE = 'bank_transactions_data.csv'
MODEL_FILE = 'random_forest_model.pkl'
RANDOM_STATE = 42
TEST_SIZE = 0.2

class RandomForestTransactionModel:
    """Random Forest model for bank transaction analysis"""
    
    def __init__(self, random_state=RANDOM_STATE):
        self.random_state = random_state
        self.model = None
        self.label_encoders = {}
        self.feature_names = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.predictions = None
        
    def load_data(self, filepath):
        """Load CSV data"""
        print(f"Loading data from {filepath}...")
        self.df = pd.read_csv(filepath)
        print(f"Data shape: {self.df.shape}")
        print(f"\nColumns: {self.df.columns.tolist()}")
        print(f"\nFirst few rows:\n{self.df.head()}")
        return self.df
    
    def explore_data(self):
        """Explore data statistics"""
        print("\n" + "="*50)
        print("DATA EXPLORATION")
        print("="*50)
        print(f"\nData types:\n{self.df.dtypes}")
        print(f"\nMissing values:\n{self.df.isnull().sum()}")
        print(f"\nBasic statistics:\n{self.df.describe()}")
        
        # Check target variable distribution
        if 'TransactionType' in self.df.columns:
            print(f"\nTransaction Type Distribution:\n{self.df['TransactionType'].value_counts()}")
    
    def preprocess_data(self, target_column='TransactionType'):
        """Preprocess and prepare data for modeling"""
        print("\n" + "="*50)
        print("DATA PREPROCESSING")
        print("="*50)
        
        df = self.df.copy()
        
        # Drop unnecessary columns
        drop_columns = ['TransactionID', 'AccountID', 'TransactionDate', 'PreviousTransactionDate', 'IP Address']
        df = df.drop(columns=[col for col in drop_columns if col in df.columns])
        print(f"\nDropped columns: {[col for col in drop_columns if col in self.df.columns]}")
        
        # Separate target and features
        if target_column not in df.columns:
            raise ValueError(f"{target_column} not found in dataset")
        
        y = df[target_column]
        X = df.drop(columns=[target_column])
        
        # Encode categorical variables
        print("\nEncoding categorical variables...")
        categorical_features = X.select_dtypes(include=['object']).columns
        
        for col in categorical_features:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col])
            self.label_encoders[col] = le
            print(f"  Encoded {col}")
        
        # Encode target variable
        le_target = LabelEncoder()
        y = le_target.fit_transform(y)
        self.label_encoders['target'] = le_target
        print(f"  Encoded target variable ({target_column})")
        
        self.feature_names = X.columns.tolist()
        
        return X, y
    
    def split_data(self, X, y, test_size=TEST_SIZE):
        """Split data into train and test sets"""
        print("\n" + "="*50)
        print("DATA SPLITTING")
        print("="*50)
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state, stratify=y
        )
        
        print(f"Training set size: {self.X_train.shape}")
        print(f"Test set size: {self.X_test.shape}")
        print(f"Training set class distribution:\n{pd.Series(self.y_train).value_counts()}")
        print(f"Test set class distribution:\n{pd.Series(self.y_test).value_counts()}")
    
    def train_model(self, n_estimators=100, max_depth=20, random_state=None):
        """Train Random Forest model"""
        print("\n" + "="*50)
        print("MODEL TRAINING")
        print("="*50)
        
        if random_state is None:
            random_state = self.random_state
        
        print(f"\nTraining Random Forest with {n_estimators} estimators...")
        print(f"Max depth: {max_depth}")
        
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1,
            verbose=0
        )
        
        self.model.fit(self.X_train, self.y_train)
        print("Model training completed!")
    
    def evaluate_model(self):
        """Evaluate model performance"""
        print("\n" + "="*50)
        print("MODEL EVALUATION")
        print("="*50)
        
        # Predictions
        self.predictions = self.model.predict(self.X_test)
        predictions_proba = self.model.predict_proba(self.X_test)
        
        # Metrics
        accuracy = accuracy_score(self.y_test, self.predictions)
        precision = precision_score(self.y_test, self.predictions, average='weighted', zero_division=0)
        recall = recall_score(self.y_test, self.predictions, average='weighted', zero_division=0)
        f1 = f1_score(self.y_test, self.predictions, average='weighted', zero_division=0)
        
        print(f"\nAccuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        
        # ROC-AUC if binary classification
        if len(np.unique(self.y_test)) == 2:
            roc_auc = roc_auc_score(self.y_test, predictions_proba[:, 1])
            print(f"ROC-AUC:   {roc_auc:.4f}")
        
        print(f"\nConfusion Matrix:\n{confusion_matrix(self.y_test, self.predictions)}")
        print(f"\nClassification Report:\n{classification_report(self.y_test, self.predictions)}")
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, self.X_train, self.y_train, cv=5)
        print(f"\nCross-validation scores: {cv_scores}")
        print(f"Mean CV score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    
    def feature_importance(self, top_n=15):
        """Display feature importance"""
        print("\n" + "="*50)
        print("FEATURE IMPORTANCE")
        print("="*50)
        
        if self.model is None:
            raise ValueError("Model is not trained yet")
        
        importance = self.model.feature_importances_
        feature_imp_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        print(f"\nTop {top_n} Important Features:")
        print(feature_imp_df.head(top_n))
        
        # Plot
        plt.figure(figsize=(10, 6))
        sns.barplot(data=feature_imp_df.head(top_n), x='importance', y='feature', palette='viridis')
        plt.title('Top 15 Feature Importance', fontsize=14, fontweight='bold')
        plt.xlabel('Importance')
        plt.tight_layout()
        plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
        print("\nFeature importance plot saved as 'feature_importance.png'")
        
        return feature_imp_df
    
    def plot_confusion_matrix(self):
        """Plot confusion matrix"""
        cm = confusion_matrix(self.y_test, self.predictions)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True)
        plt.title('Confusion Matrix', fontsize=14, fontweight='bold')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        print("Confusion matrix plot saved as 'confusion_matrix.png'")
    
    def save_model(self, filepath=MODEL_FILE):
        """Save trained model"""
        if self.model is None:
            raise ValueError("Model is not trained yet")
        
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'label_encoders': self.label_encoders,
                'feature_names': self.feature_names
            }, f)
        print(f"\nModel saved to {filepath}")
    
    def load_model(self, filepath=MODEL_FILE):
        """Load trained model"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.label_encoders = data['label_encoders']
            self.feature_names = data['feature_names']
        print(f"Model loaded from {filepath}")
    
    def predict(self, X):
        """Make predictions on new data"""
        if self.model is None:
            raise ValueError("Model is not trained yet")
        return self.model.predict(X)
    
    def predict_proba(self, X):
        """Get prediction probabilities"""
        if self.model is None:
            raise ValueError("Model is not trained yet")
        return self.model.predict_proba(X)


def main():
    """Main training pipeline"""
    print("\n" + "="*50)
    print("RANDOM FOREST TRAINING PIPELINE")
    print("="*50)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Initialize model
    model = RandomForestTransactionModel()
    
    # Load and explore data
    model.load_data(CSV_FILE)
    model.explore_data()
    
    # Preprocess
    X, y = model.preprocess_data(target_column='TransactionType')
    model.split_data(X, y)
    
    # Train
    model.train_model(n_estimators=100, max_depth=20)
    
    # Evaluate
    model.evaluate_model()
    
    # Feature importance
    model.feature_importance(top_n=15)
    
    # Visualizations
    model.plot_confusion_matrix()
    
    # Save model
    model.save_model()
    
    print(f"\nEnd time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*50)
    print("Training pipeline completed!")
    print("="*50)
    
    return model


if __name__ == "__main__":
    trained_model = main()
