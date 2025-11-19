"""
Train Autism Detection Video Model
"""

import os
import numpy as np
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    roc_curve, auc, precision_recall_curve
)
from model.video_analyzer import VideoAnalyzer
import warnings
warnings.filterwarnings('ignore')

class VideoModelTrainer:
    """Train autism detection model using video features"""
    
    def __init__(self):
        self.analyzer = VideoAnalyzer()
        self.model = None
        self.scaler = None
        
    def extract_dataset_features(self, autism_dir, typical_dir):
        """Extract features from all videos"""
        
        print("\n" + "="*60)
        print("📊 EXTRACTING FEATURES FROM VIDEO DATASET")
        print("="*60 + "\n")
        
        features_list = []
        labels_list = []
        filenames = []
        
        # Process autism videos
        print("🔴 Processing AUTISM videos...")
        autism_videos = [f for f in os.listdir(autism_dir) if f.endswith(('.mp4', '.avi', '.mov'))]
        
        for idx, video_file in enumerate(autism_videos, 1):
            video_path = os.path.join(autism_dir, video_file)
            print(f"   [{idx}/{len(autism_videos)}] {video_file}")
            
            try:
                features = self.analyzer.extract_features(video_path)
                features_list.append(features)
                labels_list.append(1)  # 1 = Autism
                filenames.append(video_file)
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
        
        # Process typical videos
        print(f"\n🟢 Processing TYPICAL videos...")
        typical_videos = [f for f in os.listdir(typical_dir) if f.endswith(('.mp4', '.avi', '.mov'))]
        
        for idx, video_file in enumerate(typical_videos, 1):
            video_path = os.path.join(typical_dir, video_file)
            print(f"   [{idx}/{len(typical_videos)}] {video_file}")
            
            try:
                features = self.analyzer.extract_features(video_path)
                features_list.append(features)
                labels_list.append(0)  # 0 = Typical
                filenames.append(video_file)
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
        
        print(f"\n✅ Feature extraction complete!")
        print(f"   Total videos processed: {len(features_list)}")
        print(f"   Autism videos: {sum(labels_list)}")
        print(f"   Typical videos: {len(labels_list) - sum(labels_list)}")
        
        # Convert to numpy arrays
        X = np.array(features_list)
        y = np.array(labels_list)
        
        # Save features
        os.makedirs('data/extracted_features', exist_ok=True)
        
        df = pd.DataFrame(X)
        df['label'] = y
        df['filename'] = filenames
        df.to_csv('data/extracted_features/video_features.csv', index=False)
        
        print(f"\n💾 Features saved to: data/extracted_features/video_features.csv")
        
        return X, y, filenames
    
    def train_model(self, X, y):
        """Train Random Forest model"""
        
        print("\n" + "="*60)
        print("🤖 TRAINING AUTISM DETECTION MODEL")
        print("="*60 + "\n")
        
        # Split dataset
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"📊 Dataset split:")
        print(f"   Training set: {len(X_train)} samples")
        print(f"   Testing set: {len(X_test)} samples")
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest
        print(f"\n🌲 Training Random Forest Classifier...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)
        
        # Accuracy
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n✅ Training complete!")
        print(f"   Accuracy: {accuracy*100:.2f}%")
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5)
        print(f"   Cross-validation scores: {cv_scores}")
        print(f"   Mean CV accuracy: {cv_scores.mean()*100:.2f}% (+/- {cv_scores.std()*2*100:.2f}%)")
        
        # Classification report
        print(f"\n📊 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Typical', 'Autism']))
        
        # Save model
        os.makedirs('model', exist_ok=True)
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'accuracy': accuracy,
            'feature_names': [f'feature_{i}' for i in range(X.shape[1])]
        }
        
        joblib.dump(model_data, 'model/autism_video_model.pkl')
        print(f"\n💾 Model saved to: model/autism_video_model.pkl")
        
        # Visualizations
        self._plot_results(y_test, y_pred, y_pred_proba, accuracy)
        
        return accuracy
    
    def _plot_results(self, y_test, y_pred, y_pred_proba, accuracy):
        """Create visualization plots"""
        
        print(f"\n📈 Generating plots...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0, 0],
                    xticklabels=['Typical', 'Autism'],
                    yticklabels=['Typical', 'Autism'])
        axes[0, 0].set_title('Confusion Matrix')
        axes[0, 0].set_ylabel('True Label')
        axes[0, 0].set_xlabel('Predicted Label')
        
        # 2. ROC Curve
        fpr, tpr, _ = roc_curve(y_test, y_pred_proba[:, 1])
        roc_auc = auc(fpr, tpr)
        
        axes[0, 1].plot(fpr, tpr, color='darkorange', lw=2,
                        label=f'ROC curve (AUC = {roc_auc:.2f})')
        axes[0, 1].plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
        axes[0, 1].set_xlabel('False Positive Rate')
        axes[0, 1].set_ylabel('True Positive Rate')
        axes[0, 1].set_title('ROC Curve')
        axes[0, 1].legend(loc="lower right")
        axes[0, 1].grid(True)
        
        # 3. Precision-Recall Curve
        precision, recall, _ = precision_recall_curve(y_test, y_pred_proba[:, 1])
        
        axes[1, 0].plot(recall, precision, color='blue', lw=2)
        axes[1, 0].set_xlabel('Recall')
        axes[1, 0].set_ylabel('Precision')
        axes[1, 0].set_title('Precision-Recall Curve')
        axes[1, 0].grid(True)
        
        # 4. Feature Importance
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = self.model.feature_importances_
            indices = np.argsort(feature_importance)[-10:]  # Top 10
            
            axes[1, 1].barh(range(len(indices)), feature_importance[indices])
            axes[1, 1].set_yticks(range(len(indices)))
            axes[1, 1].set_yticklabels([f'Feature {i}' for i in indices])
            axes[1, 1].set_xlabel('Importance')
            axes[1, 1].set_title('Top 10 Feature Importances')
        
        plt.tight_layout()
        plt.savefig('model/training_results.png', dpi=300, bbox_inches='tight')
        print(f"💾 Plots saved to: model/training_results.png")
        
        plt.close()

def main():
    """Main training function"""
    
    print("\n" + "="*60)
    print("🎬 AUTISM DETECTION VIDEO MODEL TRAINING")
    print("="*60)
    
    # Paths
    autism_dir = 'data/videos/autism_videos'
    typical_dir = 'data/videos/typical_videos'
    
    # Check directories
    if not os.path.exists(autism_dir) or not os.path.exists(typical_dir):
        print(f"\n❌ ERROR: Video directories not found!")
        print(f"\nPlease create these directories and add videos:")
        print(f"   {autism_dir}/")
        print(f"   {typical_dir}/")
        return
    
    # Count videos
    autism_count = len([f for f in os.listdir(autism_dir) if f.endswith(('.mp4', '.avi', '.mov'))])
    typical_count = len([f for f in os.listdir(typical_dir) if f.endswith(('.mp4', '.avi', '.mov'))])
    
    print(f"\n📹 Dataset found:")
    print(f"   Autism videos: {autism_count}")
    print(f"   Typical videos: {typical_count}")
    print(f"   Total: {autism_count + typical_count}")
    
    if autism_count < 10 or typical_count < 10:
        print(f"\n⚠️  WARNING: Small dataset!")
        print(f"   Recommended minimum: 20 videos per class")
        print(f"   For better accuracy, collect more videos")
    
    # Initialize trainer
    trainer = VideoModelTrainer()
    
    # Extract features
    X, y, filenames = trainer.extract_dataset_features(autism_dir, typical_dir)
    
    # Train model
    accuracy = trainer.train_model(X, y)
    
    print(f"\n" + "="*60)
    print(f"✅ TRAINING COMPLETE!")
    print(f"   Final Accuracy: {accuracy*100:.2f}%")
    print(f"   Model saved: model/autism_video_model.pkl")
    print(f"="*60 + "\n")

if __name__ == "__main__":
    main()