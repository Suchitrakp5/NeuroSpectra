
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os

class NeuroSpectraMLTrainer:
    def __init__(self):
        self.scaler = StandardScaler()
        self.model = None
        self.feature_names = [
            'RMS Energy', 'Estimated Pitch (Hz)', 'Zero Crossing Rate',
            'Prosody Score', 'Pitch Variability', 'Pause Count',
            'Energy Variance', 'Speaking Rate'
        ]
    
    def load_data_from_csvs(self, data_folder):
        """
        Load multiple CSV files exported from NeuroSpectra
        
        Expected CSV format from NeuroSpectra:
        Feature,Value
        Duration (seconds),2.50
        Sample Rate,44100
        RMS Energy,15.23
        ...
        
        Filename convention:
        - autism_*.csv or asd_*.csv or lt_*.csv → Label: 1 (Autism)
        - typical_*.csv or td_*.csv or normal_*.csv → Label: 0 (Typical)
        """
        all_features = []
        all_labels = []
        
        if not os.path.exists(data_folder):
            raise FileNotFoundError(f"Folder not found: {data_folder}")
        
        csv_files = [f for f in os.listdir(data_folder) if f.endswith('.csv')]
        
        if not csv_files:
            raise ValueError(f"No CSV files found in {data_folder}")
        
        print(f"Found {len(csv_files)} CSV files")
        print("=" * 60)
        
        for csv_file in csv_files:
            filepath = os.path.join(data_folder, csv_file)
            
            # Determine label from filename
            filename_lower = csv_file.lower()
            if any(keyword in filename_lower for keyword in ['autism', 'asd', 'lt', 'impaired']):
                label = 1  # Autism/Atypical
                label_name = "Autism"
            elif any(keyword in filename_lower for keyword in ['typical', 'td', 'normal', 'control']):
                label = 0  # Typical
                label_name = "Typical"
            else:
                print(f"⚠ Warning: Cannot determine label for {csv_file}, skipping...")
                continue
            
            # Read CSV
            try:
                df = pd.read_csv(filepath)
                
                # Extract features (excluding Duration and Sample Rate)
                features = {
                    'RMS Energy': float(df[df['Feature'] == 'RMS Energy']['Value'].values[0]),
                    'Estimated Pitch (Hz)': float(df[df['Feature'] == 'Estimated Pitch (Hz)']['Value'].values[0]),
                    'Zero Crossing Rate': float(df[df['Feature'] == 'Zero Crossing Rate']['Value'].values[0]),
                    'Prosody Score': float(df[df['Feature'] == 'Prosody Score']['Value'].values[0]),
                    'Pitch Variability': float(df[df['Feature'] == 'Pitch Variability']['Value'].values[0]),
                    'Pause Count': int(df[df['Feature'] == 'Pause Count']['Value'].values[0]),
                    'Energy Variance': float(df[df['Feature'] == 'Energy Variance']['Value'].values[0]),
                    'Speaking Rate': float(df[df['Feature'] == 'Speaking Rate']['Value'].values[0])
                }
                
                all_features.append(list(features.values()))
                all_labels.append(label)
                print(f"✓ {csv_file:40s} → {label_name}")
                
            except Exception as e:
                print(f"✗ Error processing {csv_file}: {e}")
                continue
        
        print("=" * 60)
        
        if len(all_features) < 10:
            print(f"\n⚠ WARNING: Only {len(all_features)} samples found!")
            print("You need at least 10-20 samples (preferably 50+) for reliable training.")
            print("For testing purposes, we'll proceed, but results may be unreliable.")
        
        return np.array(all_features), np.array(all_labels)
    
    def load_data_from_combined_csv(self, csv_path):
        """
        Load from a single combined CSV file
        
        Expected format:
        RMS Energy,Estimated Pitch (Hz),Zero Crossing Rate,Prosody Score,Pitch Variability,Pause Count,Energy Variance,Speaking Rate,Label
        15.23,245.67,0.0234,23.4,1.23,12,8.45,120.5,1
        ...
        
        Label: 0 = Typical, 1 = Autism
        """
        df = pd.read_csv(csv_path)
        
        X = df[self.feature_names].values
        y = df['Label'].values
        
        return X, y
    
    def train_model(self, X, y, model_type='random_forest', test_size=0.3):
        """
        Train the autism detection model
        
        Args:
            X: Feature matrix
            y: Labels (0=Typical, 1=Autism)
            model_type: 'random_forest' or 'svm'
            test_size: Proportion of test data (default 0.3)
        """
        print(f"\n{'='*60}")
        print("TRAINING NEUROSPECTRA AUTISM DETECTION MODEL")
        print(f"{'='*60}\n")
        
        # Check if we have enough samples
        if len(y) < 4:
            raise ValueError("Need at least 4 samples to train! Please add more CSV files.")
        
        # Adjust test size for small datasets
        if len(y) < 10:
            test_size = 0.2
            print(f"⚠ Small dataset detected. Using test_size={test_size}")
        
        # Split data
        try:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42, stratify=y
            )
        except ValueError:
            # If stratify fails (not enough samples per class), don't stratify
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )
        
        print(f"Training samples: {len(X_train)} (Autism: {sum(y_train)}, Typical: {len(y_train) - sum(y_train)})")
        print(f"Testing samples: {len(X_test)} (Autism: {sum(y_test)}, Typical: {len(y_test) - sum(y_test)})")
        
        # Normalize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Select and train model
        if model_type == 'random_forest':
            print("\nTraining Random Forest Classifier...")
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                class_weight='balanced'
            )
        elif model_type == 'svm':
            print("\nTraining Support Vector Machine...")
            self.model = SVC(
                kernel='rbf',
                C=1.0,
                gamma='scale',
                class_weight='balanced',
                probability=True,  # Enable probability estimates
                random_state=42
            )
        else:
            raise ValueError("model_type must be 'random_forest' or 'svm'")
        
        # Train
        self.model.fit(X_train_scaled, y_train)
        
        # Cross-validation (only if enough samples)
        if len(y_train) >= 5:
            cv_folds = min(5, len(y_train))
            print(f"\nPerforming {cv_folds}-Fold Cross-Validation...")
            cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=cv_folds)
            print(f"Cross-Validation Accuracy: {cv_scores.mean():.2%} (+/- {cv_scores.std():.2%})")
        
        # Predictions
        y_pred = self.model.predict(X_test_scaled)
        
        # Evaluation metrics
        print(f"\n{'='*60}")
        print("MODEL PERFORMANCE METRICS")
        print(f"{'='*60}\n")
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        
        print(f"Accuracy:  {accuracy:.2%}")
        print(f"Precision: {precision:.2%}")
        print(f"Recall:    {recall:.2%}")
        print(f"F1-Score:  {f1:.2%}")
        
        print(f"\n{'-'*60}")
        print("CLASSIFICATION REPORT")
        print(f"{'-'*60}\n")
        print(classification_report(y_test, y_pred, target_names=['Typical', 'Autism'], zero_division=0))
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        print("[[True Typical, False Autism]\n [False Typical, True Autism]]")
        
        # Feature Importance (for Random Forest)
        if model_type == 'random_forest':
            print(f"\n{'-'*60}")
            print("FEATURE IMPORTANCE")
            print(f"{'-'*60}")
            importances = self.model.feature_importances_
            for feat, imp in sorted(zip(self.feature_names, importances), key=lambda x: x[1], reverse=True):
                bar = '█' * int(imp * 50)
                print(f"{feat:30s} {imp:.4f} {bar}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm
        }
    
    def save_model(self, filename='model/audio_autism_model.pkl'):
        """Save trained model"""
        if self.model is None:
            raise ValueError("No model to save!")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names
        }
        joblib.dump(model_data, filename)
        print(f"\n✓ Model saved as '{filename}'")
    
    def load_model(self, filename='model/audio_autism_model.pkl'):
        """Load trained model"""
        model_data = joblib.load(filename)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        print(f"✓ Model loaded from '{filename}'")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    
    print("=" * 60)
    print("NeuroSpectra - Phase 2: ML Training System")
    print("=" * 60)
    
    # Initialize trainer
    trainer = NeuroSpectraMLTrainer()
    
    # OPTION 1: Load from folder of CSV files (exported from NeuroSpectra)
    try:
        print("\nStep 1: Loading CSV files from 'data/audio_features' folder...")
        X, y = trainer.load_data_from_csvs('model/data/audio_features')
        
        if len(X) == 0:
            raise ValueError("No valid samples loaded!")
        
        # Train model
        print("\nStep 2: Training model...")
        results = trainer.train_model(X, y, model_type='random_forest')
        
        # Save model to the correct location
        print("\nStep 3: Saving model...")
        trainer.save_model('model/audio_autism_model.pkl')
        
        print(f"\n{'='*60}")
        print("✅ TRAINING COMPLETE!")
        print(f"{'='*60}")
        print("\nNext steps:")
        print("1. Update prediction_api.py line 16:")
        print("   MODEL_PATH = 'model/audio_autism_model.pkl'")
        print("2. Restart your Flask server:")
        print("   python prediction_api.py")
        print("3. Test predictions with your frontend")
        print(f"{'='*60}")
        
    except FileNotFoundError:
        print(f"\n❌ ERROR: Folder 'data/audio_features' not found!")
        print("\n" + "="*60)
        print("SETUP INSTRUCTIONS")
        print("="*60)
        print("\n1. Create the folder:")
        print("   mkdir data")
        print("   mkdir data\\audio_features  (Windows)")
        print("   mkdir data/audio_features   (Mac/Linux)")
        print("\n2. Export CSV files from NeuroSpectra frontend:")
        print("   - Upload audio to the purple interface")
        print("   - Click 'Export CSV' button")
        print("   - Save with appropriate names:")
        print("     • autism_sample1.csv, asd_child2.csv, etc.")
        print("     • typical_sample1.csv, td_child2.csv, etc.")
        print("\n3. Place all CSV files in data/audio_features/")
        print("\n4. Run this script again:")
        print("   python train_audio_model.py")
        print("="*60)
        
    except ValueError as e:
        print(f"\n❌ ERROR: {e}")
        print("\nPlease ensure:")
        print("- CSV files are in 'data/audio_features' folder")
        print("- Filenames contain 'autism' or 'typical' for auto-labeling")
        print("- You have at least 4 samples (2 autism, 2 typical)")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        
    print("\n" + "="*60)
    print("EXAMPLE PREDICTION USAGE")
    print("="*60)
    print("\nAfter training, use the model like this:")
    print("```python")
    print("from train_audio_model import NeuroSpectraMLTrainer")
    print("trainer = NeuroSpectraMLTrainer()")
    print("trainer.load_model('model/audio_autism_model.pkl')")
    print("features = [3.25, 2102.67, 8.76, 24.2, 8.76, 184, 2.42, 60]")
    print("prediction, confidence = trainer.predict(features)")
    print("print('Autism' if prediction == 1 else 'Typical', f'({confidence:.1%})')")
    print("```")
    print("="*60)