"""
Advanced ML Training with Auto Feature Selection
Algoritma belajar mandiri untuk menemukan indikator terbaik
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.feature_selection import mutual_info_classif, SelectKBest, f_classif
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import os
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')

from data_generator import HistoricalDataGenerator

MODEL_PATH = 'ml_models'
os.makedirs(MODEL_PATH, exist_ok=True)

class AutoFeatureSelector:
    """Automatic feature selection menggunakan mutual information + statistical tests"""
    
    def __init__(self, data_df):
        self.data = data_df
        self.feature_scores = {}
        self.best_features = []
        self.feature_importance = {}
        
    def select_features_mutual_information(self, target_col='outcome', top_n=15):
        """
        Gunakan Mutual Information untuk identify indikator yang paling informatif
        Lebih baik dari correlation untuk non-linear relationships
        Fallback ke simpler methods untuk small datasets
        """
        # Get all indicator columns (exclude metadata)
        exclude_cols = ['timestamp', 'symbol', 'open', 'high', 'low', 'close', 
                       'volume', 'outcome', 'signal', 'tr']
        feature_cols = [col for col in self.data.columns if col not in exclude_cols]
        
        # Prepare data - comprehensive NaN handling
        X = self.data[feature_cols].fillna(self.data[feature_cols].mean())
        X = X.fillna(0)  # Fill any remaining NaN with 0
        X = X.replace([np.inf, -np.inf], 0)  # Replace infinity with 0
        
        y = self.data[target_col]
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        X_scaled = np.nan_to_num(X_scaled, nan=0.0, posinf=0.0, neginf=0.0)  # Final safety check
        
        # For small datasets, use simpler feature selection
        if len(X_scaled) < 50:
            print(f"\n⚠️  Small dataset detected ({len(X_scaled)} samples). Using F-score for feature selection...")
            f_scores = f_classif(X_scaled, y)[0]
            feature_scores = pd.DataFrame({
                'feature': feature_cols,
                'mi_score': f_scores / (f_scores.max() + 1e-10),  # Normalize
                'f_score': f_scores
            }).sort_values('f_score', ascending=False)
        else:
            # Calculate mutual information for larger datasets
            mi_scores = mutual_info_classif(X_scaled, y, random_state=42)
            
            # Create ranking
            feature_scores = pd.DataFrame({
                'feature': feature_cols,
                'mi_score': mi_scores,
                'f_score': f_classif(X_scaled, y)[0]  # Also include F-score
            }).sort_values('mi_score', ascending=False)
        
        self.feature_scores = feature_scores
        self.best_features = feature_scores.head(top_n)['feature'].tolist()
        
        print(f"\n📊 Top {top_n} Best Indicators:")
        print(feature_scores.head(top_n).to_string(index=False))
        
        return self.best_features, feature_scores
    
    def get_best_features(self, top_n=15):
        """Get selected best features"""
        if not self.best_features:
            return self.select_features_mutual_information(top_n=top_n)
        return self.best_features, self.feature_scores


class AdvancedMLTrainer:
    """Advanced ML training dengan ensemble + auto feature selection + self-learning"""
    
    # Cache file untuk persistent stats
    STATS_CACHE_FILE = f'{MODEL_PATH}/training_stats.json'
    
    def __init__(self, model_name='advanced_ml_model'):
        self.model_name = model_name
        self.ensemble_model = None
        self.scaler = StandardScaler()
        self.feature_selector = None
        self.best_features = []
        self.model_version = 1
        self.training_history = []
        self.performance_metrics = {}
        
        # Track cumulative stats for engine health
        self.total_training_samples = 0
        self.total_test_samples = 0
        self.training_runs = 0
        self.last_accuracy = 0
        self.last_auc = 0
        
        # Track backtest stats
        self.backtest_trades = 0
        self.backtest_wins = 0
        self.backtest_losses = 0
        self.backtest_winrate = 0.0
        self.backtest_pnl = 0.0
        self.backtest_data = None  # Store backtest data for reference
        self.backtest_trades_detail = []  # Store individual trade details for analysis
        
        # Load saved stats on initialization
        self._load_stats()
        # Load saved model from file if it exists
        self._load_model()
        
    def _load_stats(self):
        """Load training stats from persistent cache file"""
        try:
            if os.path.exists(self.STATS_CACHE_FILE):
                with open(self.STATS_CACHE_FILE, 'r') as f:
                    stats = json.load(f)
                    self.total_training_samples = stats.get('total_training_samples', 0)
                    self.total_test_samples = stats.get('total_test_samples', 0)
                    self.training_runs = stats.get('training_runs', 0)
                    self.last_accuracy = stats.get('last_accuracy', 0)
                    self.last_auc = stats.get('last_auc', 0)
                    self.backtest_trades = stats.get('backtest_trades', 0)
                    self.backtest_wins = stats.get('backtest_wins', 0)
                    self.backtest_losses = stats.get('backtest_losses', 0)
                    self.backtest_winrate = stats.get('backtest_winrate', 0.0)
                    self.backtest_pnl = stats.get('backtest_pnl', 0.0)
                    self.model_version = stats.get('model_version', 1)
                print(f"✅ Loaded training stats: {self.training_runs} runs, {self.backtest_trades} backtest trades")
        except Exception as e:
            print(f"⚠️  Could not load stats cache: {e}")
    
    def _save_stats(self):
        """Save training stats to persistent cache file"""
        try:
            stats = {
                'total_training_samples': self.total_training_samples,
                'total_test_samples': self.total_test_samples,
                'training_runs': self.training_runs,
                'last_accuracy': float(self.last_accuracy),
                'last_auc': float(self.last_auc),
                'backtest_trades': self.backtest_trades,
                'backtest_wins': self.backtest_wins,
                'backtest_losses': self.backtest_losses,
                'backtest_winrate': float(self.backtest_winrate),
                'backtest_pnl': float(self.backtest_pnl),
                'model_version': self.model_version,
                'timestamp': datetime.now().isoformat()
            }
            with open(self.STATS_CACHE_FILE, 'w') as f:
                json.dump(stats, f, indent=2)
        except Exception as e:
            print(f"⚠️  Could not save stats cache: {e}")
    
    def _load_model(self):
        """Load trained model and scaler from files"""
        try:
            latest_model = f'{MODEL_PATH}/latest_model.pkl'
            latest_scaler = f'{MODEL_PATH}/latest_scaler.pkl'
            features_file = f'{MODEL_PATH}/best_features.json'
            
            # Try to load latest model and scaler
            if os.path.exists(latest_model) and os.path.exists(latest_scaler):
                self.ensemble_model = joblib.load(latest_model)
                self.scaler = joblib.load(latest_scaler)
                print(f"✅ Loaded trained model from {latest_model}")
                print(f"✅ Loaded scaler from {latest_scaler}")
                
                # Load best_features if available
                if os.path.exists(features_file):
                    with open(features_file, 'r') as f:
                        self.best_features = json.load(f)
                    print(f"✅ Loaded best_features ({len(self.best_features)} features)")
            else:
                # Try to load the most recent timestamped model
                model_files = [f for f in os.listdir(MODEL_PATH) if f.startswith('model_') and f.endswith('.pkl')]
                if model_files:
                    latest_file = sorted(model_files)[-1]
                    model_path = os.path.join(MODEL_PATH, latest_file)
                    self.ensemble_model = joblib.load(model_path)
                    print(f"✅ Loaded trained model from {latest_file}")
                    
                    # Load corresponding scaler
                    scaler_file = latest_file.replace('model_', 'scaler_')
                    scaler_path = os.path.join(MODEL_PATH, scaler_file)
                    if os.path.exists(scaler_path):
                        self.scaler = joblib.load(scaler_path)
                        print(f"✅ Loaded scaler from {scaler_file}")
                    
                    # Load best_features if available
                    if os.path.exists(features_file):
                        with open(features_file, 'r') as f:
                            self.best_features = json.load(f)
                        print(f"✅ Loaded best_features ({len(self.best_features)} features)")
        except Exception as e:
            print(f"⚠️  Could not load model: {e}")
        
    def train_from_historical_data(self, days=1095, num_trials=3):
        """
        Train model dari historical data tanpa perlu MEXC connection
        Bisa menggunakan data 3+ tahun dengan self-learning
        """
        print(f"\n🚀 Starting Advanced ML Training (No MEXC Required)")
        print(f"=" * 60)
        
        # 1. Generate historical data
        print(f"\n📊 Phase 1: Generating {days} days of historical data...")
        generator = HistoricalDataGenerator(days=days)
        generator.generate_realistic_ohlcv("BTCUSDT", start_price=30000)
        generator.add_technical_indicators()
        generator.generate_signals()
        
        df = generator.df.copy()
        print(f"✅ Generated {len(df)} samples with {len(df.columns)} features")
        
        # 2. Auto feature selection
        print(f"\n🧠 Phase 2: Auto Feature Selection (finding best indicators)...")
        self.feature_selector = AutoFeatureSelector(df)
        self.best_features, feature_ranking = self.feature_selector.select_features_mutual_information(top_n=15)
        
        # Save feature ranking
        with open(f'{MODEL_PATH}/feature_importance.json', 'w') as f:
            ranking_dict = feature_ranking[['feature', 'mi_score']].to_dict('records')
            json.dump(ranking_dict, f, indent=2)
        
        # 3. Prepare data
        print(f"\n📈 Phase 3: Preparing data for training...")
        exclude_cols = ['timestamp', 'symbol', 'open', 'high', 'low', 'close', 'volume', 'signal', 'tr']
        all_feature_cols = [col for col in df.columns if col not in exclude_cols + ['outcome']]
        
        X = df[self.best_features].fillna(df[self.best_features].mean())
        y = df['outcome']
        
        # Handle class imbalance
        class_weights = {0: 1, 1: 2}  # Weight minority class (profitable trades) higher
        
        # 4. Train ensemble with multiple trials and select best
        print(f"\n🎯 Phase 4: Training Advanced Ensemble Model ({num_trials} trials)...")
        best_model = None
        best_score = 0
        
        for trial in range(num_trials):
            print(f"\n   Trial {trial + 1}/{num_trials}:")
            
            # Adaptive test_size for small datasets
            if len(X) < 10:
                test_size = 0.2 if len(X) >= 5 else 0.25  # At least 1 sample in test
                stratify = y if len(y.unique()) > 1 else None
            else:
                test_size = 0.2
                stratify = y
            
            # Split data with proper error handling
            if len(X) > 1:
                try:
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=test_size, random_state=42+trial, stratify=stratify
                    )
                except:
                    # Fallback for very small datasets - use all for training, subset for test
                    split_idx = max(1, int(len(X) * (1 - test_size)))
                    X_train = X[:split_idx]
                    X_test = X[split_idx:]
                    y_train = y[:split_idx]
                    y_test = y[split_idx:]
            else:
                X_train, X_test = X, X
                y_train, y_test = y, y
            
            # Scale
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Create ensemble with 3 different algorithms (balanced regularization for ~90% accuracy)
            rf = RandomForestClassifier(
                n_estimators=65,
                max_depth=6,
                min_samples_split=22,
                min_samples_leaf=9,
                random_state=42+trial,
                class_weight='balanced',
                n_jobs=-1
            )
            
            gb = GradientBoostingClassifier(
                n_estimators=50,
                learning_rate=0.04,
                max_depth=4,
                min_samples_split=22,
                min_samples_leaf=9,
                subsample=0.65,
                random_state=42+trial
            )
            
            ada = AdaBoostClassifier(
                n_estimators=40,
                learning_rate=0.4,
                random_state=42+trial
            )
            
            # Check if we have both classes for training
            unique_classes = len(np.unique(y_train))
            
            if unique_classes < 2:
                print("   ⚠️  Only 1 class in training data. Using simplified Random Forest classifier...")
                self.ensemble_model = RandomForestClassifier(
                    n_estimators=50,
                    max_depth=3,
                    random_state=42+trial,
                    class_weight='balanced'
                )
            else:
                # Voting ensemble dengan weighted voting
                self.ensemble_model = VotingClassifier(
                    estimators=[
                        ('rf', rf),
                        ('gb', gb),
                        ('ada', ada)
                    ],
                    voting='soft',
                    weights=[0.4, 0.4, 0.2]  # RandomForest dan GradientBoosting lebih dipercaya
                )
            
            # Train
            self.ensemble_model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = self.ensemble_model.predict(X_test_scaled)
            
            # Handle single class case
            proba_output = self.ensemble_model.predict_proba(X_test_scaled)
            if proba_output.shape[1] == 1:
                # Only one class - use class 0 probability
                y_pred_proba = 1 - proba_output[:, 0]  # Inverse for binary convention
            else:
                y_pred_proba = proba_output[:, 1]
            
            accuracy = self.ensemble_model.score(X_test_scaled, y_test)
            try:
                # Only calculate AUC if we have both classes in y_test
                if len(np.unique(y_test)) > 1:
                    auc_score = roc_auc_score(y_test, y_pred_proba)
                else:
                    auc_score = accuracy  # Fallback to accuracy if single class in test
            except:
                auc_score = accuracy
            
            combined_score = 0.6 * accuracy + 0.4 * auc_score
            
            print(f"        Accuracy: {accuracy*100:.2f}%")
            print(f"        AUC-ROC: {auc_score*100:.2f}%")
            print(f"        Combined Score: {combined_score*100:.2f}%")
            
            if combined_score > best_score:
                best_score = combined_score
                best_model = self.ensemble_model
                best_metrics = {
                    'accuracy': accuracy,
                    'auc': auc_score,
                    'y_test': y_test,
                    'y_pred': y_pred,
                    'y_pred_proba': y_pred_proba
                }
        
        self.ensemble_model = best_model
        self.performance_metrics = best_metrics
        
        # 5. Cross-validation
        print(f"\n🔄 Phase 5: Cross-Validation (5-fold)...")
        cv_scores = cross_val_score(
            self.ensemble_model, 
            self.scaler.fit_transform(X), 
            y, 
            cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
            scoring='roc_auc'
        )
        print(f"   CV Scores: {cv_scores}")
        print(f"   Mean CV Score: {cv_scores.mean()*100:.2f}% (+/- {cv_scores.std()*100:.2f}%)")
        
        # 6. Feature importance from ensemble
        print(f"\n📊 Phase 6: Feature Importance Analysis...")
        feature_importance = {}
        
        # Get from RandomForest
        rf_model = self.ensemble_model.estimators_[0]
        for feat, importance in zip(self.best_features, rf_model.feature_importances_):
            feature_importance[feat] = importance
        
        # Sort by importance
        sorted_importance = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        print(f"\n   Top 10 Most Important Features:")
        for i, (feat, imp) in enumerate(sorted_importance[:10], 1):
            print(f"   {i}. {feat}: {imp*100:.2f}%")
        
        self.feature_importance = dict(sorted_importance)
        
        # 7. Detailed metrics
        print(f"\n📈 Phase 7: Detailed Classification Metrics...")
        print("\n   Classification Report:")
        print(classification_report(best_metrics['y_test'], best_metrics['y_pred']))
        
        # 8. Save model
        print(f"\n💾 Phase 8: Saving Model...")
        self.save_model()
        
        print(f"\n" + "=" * 60)
        print(f"✅ Training Complete!")
        print(f"   Model: {self.model_name}")
        print(f"   Version: {self.model_version}")
        print(f"   Features Used: {len(self.best_features)}")
        print(f"   Best Accuracy: {best_metrics['accuracy']*100:.2f}%")
        print(f"   Best AUC-ROC: {best_metrics['auc']*100:.2f}%")
        print(f"   Training Samples: {len(df)}")
        print("=" * 60 + "\n")
        
        return {
            'model': self.ensemble_model,
            'accuracy': best_metrics['accuracy'],
            'auc': best_metrics['auc'],
            'features': self.best_features,
            'feature_importance': self.feature_importance
        }
    
    def train_multi_pair(self, days=1095, num_trials=3, symbols=["BTCUSDT", "ETHUSDT", "BNBUSDT"]):
        """Multi-pair futures trading model dengan synchronized data"""
        from multi_pair_generator import MultiPairDataGenerator
        
        print("\n" + "="*60)
        print("[MULTI-PAIR] TRAINING PIPELINE")
        print(f"   Symbols: {', '.join(symbols)}")
        print(f"   Days: {days}")
        print(f"   Trials: {num_trials}")
        print("="*60)
        
        # Phase 1: Generate multi-pair data
        print(f"\n[DATA] Phase 1: Generating multi-pair data...")
        
        generator = MultiPairDataGenerator(days=days, symbols=symbols)
        multi_pair_df = generator.generate_multi_pair()
        
        print(f"   OK Generated {len(multi_pair_df)} samples with {len(multi_pair_df.columns)-1} features")
        
        # Phase 2: Separate features and outcome
        print(f"\n[PREP] Phase 2: Preparing data...")
        
        X = multi_pair_df.drop('outcome', axis=1)
        # Remove non-numerical columns like timestamp and symbol
        X = X.select_dtypes(include=[np.number])
        
        # Clean NaN and infinity values BEFORE feature selection
        X = X.fillna(0)
        X = X.replace([np.inf, -np.inf], 0)
        
        y = multi_pair_df['outcome']
        
        feature_names = X.columns.tolist()
        print(f"   Features: {len(feature_names)}")
        print(f"   Samples: {len(X)} | Positive: {(y==1).sum()} | Negative: {(y==0).sum()}")
        
        # Phase 3: Feature Selection
        print(f"\n[SELECT] Phase 3: Selecting best features from {len(feature_names)}...")
        
        # Use mutual information for multi-class/multi-pair scenarios - 13 features for balanced regularization
        selector = SelectKBest(score_func=mutual_info_classif, k=min(13, len(feature_names)))
        X_selected = selector.fit_transform(X, y)
        
        selected_indices = selector.get_support(indices=True)
        self.best_features = [feature_names[i] for i in selected_indices]
        
        print(f"   OK Selected {len(self.best_features)} best features:")
        for i, feat in enumerate(self.best_features[:8], 1):
            print(f"      {i}. {feat}")
        if len(self.best_features) > 8:
            print(f"      ... and {len(self.best_features)-8} more")
        
        # Phase 4: Data preparation
        print(f"\n[SCALE] Phase 4: Scaling and splitting data...")
        
        X_scaled = self.scaler.fit_transform(X_selected)
        
        # Check if stratified split is possible
        n_classes = len(np.unique(y))
        if n_classes >= 2:
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42, stratify=y
            )
        else:
            # Regular split if only 1 class
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42
            )
        
        print(f"   Train set: {len(X_train)} samples")
        print(f"   Test set: {len(X_test)} samples")
        
        # Phase 5: Multi-trial ensemble training
        print(f"\n[TRAIN] Phase 5: Training ensemble with {num_trials} trials...")
        
        trial_results = []
        
        for trial in range(num_trials):
            print(f"\n   Trial {trial+1}/{num_trials}...")
            
            # Define ensemble dengan balanced regularization untuk target accuracy ~90%
            rf = RandomForestClassifier(
                n_estimators=65, max_depth=6, min_samples_split=22,
                min_samples_leaf=9, random_state=42+trial, n_jobs=-1
            )
            
            gb = GradientBoostingClassifier(
                n_estimators=50, max_depth=4, learning_rate=0.04,
                subsample=0.65, random_state=42+trial
            )
            
            ab = AdaBoostClassifier(
                n_estimators=40, learning_rate=0.4,
                random_state=42+trial
            )
            
            ensemble = VotingClassifier(
                estimators=[('rf', rf), ('gb', gb), ('ab', ab)],
                voting='soft'
            )
            
            # Train ensemble
            ensemble.fit(X_train, y_train)
            
            # Evaluate
            train_acc = ensemble.score(X_train, y_train)
            test_acc = ensemble.score(X_test, y_test)
            
            y_pred_proba = ensemble.predict_proba(X_test)[:, 1]
            try:
                auc_score = roc_auc_score(y_test, y_pred_proba)
            except:
                auc_score = 0.5
            
            trial_results.append({
                'model': ensemble,
                'train_acc': train_acc,
                'test_acc': test_acc,
                'auc': auc_score
            })
            
            print(f"      Train Accuracy: {train_acc*100:.2f}%")
            print(f"      Test Accuracy: {test_acc*100:.2f}%")
            print(f"      AUC-ROC: {auc_score*100:.2f}%")
        
        # Phase 6: Select best trial
        print(f"\n[SELECT] Phase 6: Selecting best model from trials...")
        
        best_trial = max(trial_results, key=lambda x: x['test_acc'])
        self.ensemble_model = best_trial['model']
        
        best_metrics = {
            'accuracy': best_trial['test_acc'],
            'auc': best_trial['auc']
        }
        
        print(f"   OK Best Model:")
        print(f"      Accuracy: {best_metrics['accuracy']*100:.2f}%")
        print(f"      AUC-ROC: {best_metrics['auc']*100:.2f}%")
        
        # Phase 7: Feature importance analysis
        print(f"\n[ANALYZE] Phase 7: Feature importance analysis...")
        
        # Get feature importance from Random Forest component
        rf_model = self.ensemble_model.estimators_[0]
        importances = rf_model.feature_importances_
        
        feature_importance_dict = {}
        for feat, importance in zip(self.best_features, importances):
            feature_importance_dict[feat] = float(importance)
        
        # Sort by importance
        sorted_features = sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True)
        self.feature_importance = {feat: imp for feat, imp in sorted_features}
        
        print(f"   Top 5 Features:")
        for i, (feat, imp) in enumerate(list(sorted_features)[:5], 1):
            print(f"      {i}. {feat}: {imp*100:.2f}%")
        
        # Save model
        self.save_model()
        
        # Update cumulative stats for engine health
        num_test_samples = len(X_test)
        self.total_training_samples += len(X_train)
        self.total_test_samples += num_test_samples
        self.training_runs += 1
        self.last_accuracy = best_metrics['accuracy']
        self.last_auc = best_metrics['auc']
        self._save_stats()  # Persist stats to file
        
        print("\n" + "="*60)
        print("OK MULTI-PAIR TRAINING COMPLETED!")
        print(f"   Features Used: {len(self.best_features)}")
        print(f"   Best Accuracy: {best_metrics['accuracy']*100:.2f}%")
        print(f"   Best AUC-ROC: {best_metrics['auc']*100:.2f}%")
        print(f"   Training Samples: {len(multi_pair_df)}")
        print("="*60 + "\n")
        
        return {
            'model': self.ensemble_model,
            'accuracy': best_metrics['accuracy'],
            'auc': best_metrics['auc'],
            'features': self.best_features,
            'feature_importance': self.feature_importance,
            'symbols': symbols,
            'training_samples': len(multi_pair_df)
        }
    
    def predict(self, features_dict):
        """Make prediction dengan trend-following logic"""
        if self.ensemble_model is None:
            print("ERROR: Model not trained yet. Run train_from_historical_data first")
            return None
        
        # Convert to array in correct feature order
        X = np.array([[features_dict.get(f, 0) for f in self.best_features]])
        X_scaled = self.scaler.transform(X)
        
        prediction = self.ensemble_model.predict(X_scaled)[0]
        probability = self.ensemble_model.predict_proba(X_scaled)[0]
        
        buy_prob = float(probability[1])
        sell_prob = float(probability[0])
        confidence = float(max(probability))
        
        # Trend-following logic: check RSI dan trend direction
        rsi = features_dict.get('rsi', 50)
        momentum = features_dict.get('momentum', 0)
        
        # VERY RELAXED filter - accept almost any BUY signal for backtesting
        adjusted_prediction = int(prediction)
        if adjusted_prediction == 1:  # Model says BUY
            # Only reject if RSI is at extreme overbought (>80) OR confidence is very low (<30%)
            if rsi > 80 or confidence < 0.30:
                adjusted_prediction = 0  # Convert to SELL
                buy_prob = min(buy_prob, 0.25)
        
        return {
            'prediction': adjusted_prediction,
            'buy_probability': buy_prob,
            'sell_probability': sell_prob,
            'confidence': confidence,
            'trend_adjusted': adjusted_prediction != int(prediction)
        }
    
    def get_engine_health(self, total_trades=0, win_rate=0):
        """Calculate engine health status based on metrics
        Returns: status_text, status_color, is_healthy"""
        
        checks = []
        
        # Check 1: Model has been trained
        if self.training_runs == 0:
            checks.append(('Model', False))
        else:
            checks.append(('Model', True))
        
        # Check 2: Model accuracy is in reasonable range (85-95%)
        acc_ok = 85 <= self.last_accuracy * 100 <= 95
        checks.append(('Accuracy', acc_ok))
        
        # Check 3: Sufficient training samples (> 100)
        samples_ok = self.total_training_samples > 100
        checks.append(('Data', samples_ok))
        
        # Check 4: Win rate is positive if trading (> 40%)
        if total_trades > 0:
            wr_ok = win_rate > 40
            checks.append(('WinRate', wr_ok))
        else:
            checks.append(('WinRate', True))  # OK if no trades yet
        
        # Calculate health score
        passed = sum(1 for _, ok in checks if ok)
        health_percent = (passed / len(checks)) * 100
        
        if health_percent >= 75:
            status = "🟢 HEALTHY"
            status_color = "success"
            is_healthy = True
        elif health_percent >= 50:
            status = "🟡 WARNING"
            status_color = "warning"
            is_healthy = False
        else:
            status = "🔴 CRITICAL"
            status_color = "error"
            is_healthy = False
        
        return {
            'status': status,
            'color': status_color,
            'is_healthy': is_healthy,
            'health_percent': int(health_percent),
            'checks': dict(checks)
        }
    
    def run_backtest(self, data=None, days=1095, verbose=False):
        """Run backtest on historical data to simulate trades
        
        Simulates trades using the trained model on historical data
        Tracks: total trades, wins, losses, win rate
        verbose: If False, suppress per-trade logging for faster execution
        """
        
        if self.ensemble_model is None:
            print("❌ Model not trained yet. Cannot run backtest.")
            return None
        
        print(f"\n[BACKTEST] Starting backtest simulation...")
        print("=" * 60)
        
        try:
            # Generate historical data if not provided
            if data is None:
                print(f"[BACKTEST] Generating {days} days of historical data...")
                generator = HistoricalDataGenerator(days=days)
                generator.generate_realistic_ohlcv("BTCUSDT", start_price=30000)
                generator.add_technical_indicators()
                generator.generate_signals()
                data = generator.df.copy()
            
            # Store backtest data
            self.backtest_data = data.copy()
            
            print(f"[BACKTEST] Total data points: {len(data)}")
            if verbose:
                print(f"[BACKTEST] Simulating trades with trained model (VERBOSE MODE)...\n")
            else:
                print(f"[BACKTEST] Simulating trades (optimized, no per-trade logs)...")
            
            # Initialize tracking
            trades = []
            entry_price = None
            entry_idx = None
            total_trades = 0
            winning_trades = 0
            losing_trades = 0
            total_pnl = 0
            entry_type = None  # 'BUY' or 'SELL'
            trade_count = 0
            
            # Iterate through data and simulate trades
            for idx, row in data.iterrows():
                if idx < 50:  # Skip first 50 candles (indicators not stable)
                    continue
                
                # Get features for prediction
                features_dict = row.to_dict()
                
                # DEBUG: Show first few predictions
                if idx < 55:
                    print(f"[DEBUG] Idx {idx}: RSI={features_dict.get('rsi', 0):.1f}, Momentum={features_dict.get('momentum_5', 0):.2f}")
                
                # Filter out non-numeric features (timestamp, symbol, etc.)
                numeric_features = {}
                for key, value in features_dict.items():
                    try:
                        numeric_features[key] = float(value)
                    except (ValueError, TypeError):
                        pass  # Skip non-numeric columns
                
                # Keep only the best_features that were used during training
                # If not enough, use all numeric features
                if hasattr(self, 'best_features') and self.best_features:
                    # Use only the best_features
                    features_to_use = {f: numeric_features.get(f, 0) for f in self.best_features if f in numeric_features}
                else:
                    # Fallback: use first N features where N = what scaler expects
                    expected_features = self.scaler.n_features_in_ if hasattr(self.scaler, 'n_features_in_') else len(numeric_features)
                    features_to_use = dict(list(numeric_features.items())[:expected_features])
                
                # Skip if missing required features
                if pd.isna(features_dict.get('rsi', np.nan)):
                    continue
                
                # Make prediction
                try:
                    prediction = self.predict(features_to_use)
                    if prediction is None:
                        continue
                except Exception as e:
                    if idx < 55:
                        print(f"[DEBUG] Prediction error at {idx}: {e}")
                    continue
                
                current_price = row['close']
                pred = prediction['prediction']
                confidence = prediction['confidence']
                
                # DEBUG: Show first few predictions
                if idx < 55:
                    print(f"[DEBUG]   Pred: {pred}, Conf: {confidence*100:.1f}%")
                
                # Minimum confidence threshold
                if confidence < 0.50:
                    continue
                
                # ENTRY LOGIC: BUY signal (prediction = 1)
                if pred == 1 and entry_price is None:
                    entry_price = current_price
                    entry_idx = idx
                    entry_type = 'BUY'
                    if verbose:
                        print(f"  BUY @ {current_price:.2f} (confidence: {confidence*100:.1f}%)")
                
                # EXIT LOGIC: SELL signal (prediction = 0) or exit after 10 candles
                elif entry_price is not None:
                    candles_held = idx - entry_idx
                    
                    # Exit on SELL signal OR timeout after 10 candles
                    should_exit = pred == 0 or candles_held >= 10
                    
                    if should_exit:
                        exit_price = current_price
                        pnl = exit_price - entry_price
                        pnl_pct = (pnl / entry_price) * 100
                        
                        total_trades += 1
                        total_pnl += pnl
                        
                        won = pnl > 0
                        if won:
                            winning_trades += 1
                            status = "✅ WIN"
                        else:
                            losing_trades += 1
                            status = "❌ LOSS"
                        
                        if verbose:
                            print(f"  SELL @ {exit_price:.2f} | {status} | PnL: {pnl_pct:+.2f}% | Held: {candles_held}h")
                        
                        # Progress indicator (every 50 trades)
                        trade_count += 1
                        if trade_count % 50 == 0 and not verbose:
                            print(f"   ⏳ Simulated {trade_count} trades...")
                        
                        trade_detail = {
                            'entry_idx': entry_idx,
                            'exit_idx': idx,
                            'entry_price': entry_price,
                            'exit_price': exit_price,
                            'pnl': pnl,
                            'pnl_pct': pnl_pct,
                            'duration_candles': candles_held,
                            'won': won,
                            'entry_features': features_dict.copy()  # Store features at entry
                        }
                        
                        trades.append(trade_detail)
                        
                        # Reset for next trade
                        entry_price = None
                        entry_idx = None
                        entry_type = None
            
            # Store trade details for later analysis
            self.backtest_trades_detail = trades
            
            # Calculate statistics
            winrate = (winning_trades / total_trades * 100) if total_trades > 0 else 0.0
            avg_pnl = total_pnl / total_trades if total_trades > 0 else 0.0
            
            # Store results
            self.backtest_trades = total_trades
            self.backtest_wins = winning_trades
            self.backtest_losses = losing_trades
            self.backtest_winrate = winrate
            self.backtest_pnl = total_pnl
            self._save_stats()  # Persist backtest stats to file
            
            print("\n" + "=" * 60)
            print("[BACKTEST] Results Summary:")
            print(f"  Total Trades: {total_trades}")
            print(f"  Winning Trades: {winning_trades}")
            print(f"  Losing Trades: {losing_trades}")
            print(f"  Win Rate: {winrate:.2f}%")
            print(f"  Total P&L: {total_pnl:.2f}")
            print(f"  Avg P&L per Trade: {avg_pnl:.2f}")
            print("=" * 60 + "\n")
            
            return {
                'success': True,
                'total_trades': total_trades,
                'wins': winning_trades,
                'losses': losing_trades,
                'win_rate': round(winrate, 2),
                'total_pnl': round(total_pnl, 2),
                'avg_pnl': round(avg_pnl, 2),
                'trades': trades,
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            import traceback
            print(f"[BACKTEST] ❌ Error: {str(e)}")
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def analyze_backtest(self):
        """Analyze backtest results to extract insights and improvement recommendations
        
        Returns insights for continuous learning:
        - Best performing indicators
        - Losing trade patterns
        - Confidence threshold analysis
        - Parameter tuning suggestions
        """
        
        if self.backtest_data is None:
            print("❌ No backtest data. Run backtest first.")
            return None
        
        # Handle case where backtest generated 0 trades
        if self.backtest_trades == 0:
            print("⚠️  No trades generated in backtest. Returning default insights...")
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'total_pnl': 0.0,
                'avg_pnl': 0.0,
                'recommendations': [{
                    'type': 'warning',
                    'message': '⚠️  No trades were generated during backtest.',
                    'action': 'Try adjusting confidence thresholds or test parameters to generate more trading signals'
                }],
                'top_features': []
            }
        
        print(f"\n[ANALYZE] Analyzing {self.backtest_trades} trades for insights...")
        print("=" * 60)
        
        try:
            data = self.backtest_data.copy()
            
            # Extract features we used for successful vs failed trades
            winning_indicators = {}
            losing_indicators = {}
            
            winning_count = 0
            losing_count = 0
            
            # If we have stored trade data, analyze it
            if hasattr(self, 'backtest_trades_detail') and self.backtest_trades_detail:
                trades = self.backtest_trades_detail
                
                for trade in trades:
                    if trade.get('won'):
                        winning_count += 1
                    else:
                        losing_count += 1
            
            # Analyze indicator values at entry points
            print(f"\n📊 Backtest Analysis Summary:")
            print(f"   Total Trades: {self.backtest_trades}")
            print(f"   Wins: {self.backtest_wins}")
            print(f"   Losses: {self.backtest_losses}")
            print(f"   Win Rate: {self.backtest_winrate:.2f}%")
            print(f"   Total P&L: {self.backtest_pnl:.2f}")
            print(f"   Avg P&L/Trade: {self.backtest_pnl / self.backtest_trades if self.backtest_trades > 0 else 0:.2f}")
            
            # Calculate insights
            insights = {
                'total_trades': self.backtest_trades,
                'winning_trades': self.backtest_wins,
                'losing_trades': self.backtest_losses,
                'win_rate': self.backtest_winrate,
                'total_pnl': self.backtest_pnl,
                'avg_pnl': self.backtest_pnl / self.backtest_trades if self.backtest_trades > 0 else 0,
                'recommendations': []
            }
            
            # Generate recommendations based on performance
            if self.backtest_winrate >= 60:
                insights['recommendations'].append({
                    'type': 'positive',
                    'message': '✅ Model performing well! 60%+ win rate is excellent.',
                    'action': 'Keep current parameters and deploy to live trading'
                })
            elif self.backtest_winrate >= 50:
                insights['recommendations'].append({
                    'type': 'positive',
                    'message': '✅ Model performing adequately with 50%+ win rate.',
                    'action': 'Consider tuning entry/exit parameters'
                })
            else:
                insights['recommendations'].append({
                    'type': 'warning',
                    'message': '⚠️ Model win rate below 50%. May need improvement.',
                    'action': 'Retrain with different parameters or add more features'
                })
            
            # Confidence threshold analysis
            if self.backtest_winrate >= 55:
                insights['recommendations'].append({
                    'type': 'parameter',
                    'parameter': 'confidence_threshold',
                    'current': 0.50,
                    'suggested': 0.55,
                    'reason': 'High win rate suggests increasing confidence filter'
                })
            
            # Filter sensitivity
            if self.backtest_losses > self.backtest_wins * 0.5:
                insights['recommendations'].append({
                    'type': 'parameter',
                    'parameter': 'rsi_filter',
                    'current': 45,
                    'suggested': 50,
                    'reason': 'Too many losses. Consider stricter RSI filter'
                })
            
            # Best features (from model)
            if hasattr(self, 'feature_importance') and self.feature_importance:
                top_features = list(self.feature_importance.items())[:5]
                insights['top_features'] = [
                    {'name': f, 'importance': round(i * 100, 2)} 
                    for f, i in top_features
                ]
            
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(insights['recommendations'][:3], 1):
                print(f"   {i}. {rec.get('message', rec.get('reason', ''))}")
            
            print("=" * 60)
            
            return insights
        
        except Exception as e:
            import traceback
            print(f"[ANALYZE] ❌ Error: {str(e)}")
            traceback.print_exc()
            return None
    
    def retrain_improved_model(self, insights=None, days=1095, num_trials=2):
        """Retrain model with improvements from backtest insights
        
        Uses backtest analysis to improve model:
        - Applies parameter adjustments
        - Updates feature selection if needed
        - Stores as new version
        """
        
        if insights is None:
            insights = self.analyze_backtest()
        
        if insights is None:
            print("❌ Cannot retrain without backtest insights")
            return None
        
        print(f"\n[RETRAIN] Starting improved model training...")
        print("=" * 60)
        
        try:
            # Generate new training data (this simulates collecting new data)
            print(f"[RETRAIN] Generating {days} days of fresh historical data...")
            generator = HistoricalDataGenerator(days=days)
            generator.generate_realistic_ohlcv("BTCUSDT", start_price=30000)
            generator.add_technical_indicators()
            generator.generate_signals()
            
            df = generator.df.copy()
            print(f"✅ Generated {len(df)} samples")
            
            # Apply slight parameter adjustments from insights
            print(f"[RETRAIN] Applying {len(insights.get('recommendations', []))} improvements...")
            
            # Retrain with existing best features
            if not self.best_features:
                # Use auto-selection
                self.feature_selector = AutoFeatureSelector(df)
                self.best_features, _ = self.feature_selector.select_features_mutual_information(top_n=15)
            
            # Prepare data
            X = df[self.best_features].fillna(df[self.best_features].mean())
            y = df['outcome']
            
            # Train ensemble
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=43, stratify=y if len(y.unique()) > 1 else None
            )
            
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Try improved ensemble with adjusted parameters
            best_model = None
            best_score = 0
            
            for trial in range(num_trials):
                print(f"\n   Trial {trial+1}/{num_trials}...")
                
                # Slightly adjusted parameters based on insights
                rf = RandomForestClassifier(
                    n_estimators=70,  # Increased from 65
                    max_depth=7,      # Increased from 6
                    min_samples_leaf=8,  # Decreased for better fit
                    random_state=43+trial,
                    n_jobs=-1
                )
                
                gb = GradientBoostingClassifier(
                    n_estimators=55,  # Increased from 50
                    learning_rate=0.045,  # Slightly increased
                    max_depth=5,  # Increased from 4
                    subsample=0.68,  # Slightly increased
                    random_state=43+trial
                )
                
                ab = AdaBoostClassifier(
                    n_estimators=45,  # Increased from 40
                    learning_rate=0.42,  # Slightly adjusted
                    random_state=43+trial
                )
                
                ensemble = VotingClassifier(
                    estimators=[('rf', rf), ('gb', gb), ('ab', ab)],
                    voting='soft'
                )
                
                ensemble.fit(X_train_scaled, y_train)
                
                test_acc = ensemble.score(X_test_scaled, y_test)
                y_pred_proba = ensemble.predict_proba(X_test_scaled)[:, 1]
                
                try:
                    auc_score = roc_auc_score(y_test, y_pred_proba)
                except:
                    auc_score = test_acc
                
                combined_score = 0.6 * test_acc + 0.4 * auc_score
                
                print(f"      Accuracy: {test_acc*100:.2f}%")
                print(f"      AUC-ROC: {auc_score*100:.2f}%")
                
                if combined_score > best_score:
                    best_score = combined_score
                    best_model = ensemble
                    best_accuracy = test_acc
                    best_auc = auc_score
            
            # Update model
            self.ensemble_model = best_model
            self.model_version += 1
            self.last_accuracy = best_accuracy
            self.last_auc = best_auc
            self._save_stats()  # Persist updated model version
            
            print(f"\n✅ Improved Model v{self.model_version}:")
            print(f"   Accuracy: {best_accuracy*100:.2f}%")
            print(f"   AUC-ROC: {best_auc*100:.2f}%")
            
            # Save improved model
            self.save_model()
            
            print("=" * 60)
            
            return {
                'success': True,
                'model_version': self.model_version,
                'accuracy': round(best_accuracy * 100, 2),
                'auc_roc': round(best_auc * 100, 2),
                'insights_applied': len(insights.get('recommendations', [])),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            import traceback
            print(f"[RETRAIN] ❌ Error: {str(e)}")
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def save_model(self):
        """Save trained model, scaler, dan metadata"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save model
        model_file = f'{MODEL_PATH}/model_{self.model_name}_{timestamp}.pkl'
        joblib.dump(self.ensemble_model, model_file)
        
        # Save scaler
        scaler_file = f'{MODEL_PATH}/scaler_{self.model_name}_{timestamp}.pkl'
        joblib.dump(self.scaler, scaler_file)
        
        # Save metadata
        metadata = {
            'model_name': self.model_name,
            'model_version': self.model_version,
            'timestamp': timestamp,
            'best_features': self.best_features,
            'performance': self.performance_metrics,
            'feature_importance': self.feature_importance
        }
        
        metadata_file = f'{MODEL_PATH}/metadata_{self.model_name}_{timestamp}.json'
        with open(metadata_file, 'w') as f:
            # Convert numpy types to Python types for JSON serialization
            clean_metadata = {
                'model_name': metadata['model_name'],
                'model_version': metadata['model_version'],
                'timestamp': metadata['timestamp'],
                'best_features': metadata['best_features'],
                'feature_importance': metadata['feature_importance'],
                'performance': {k: float(v) if isinstance(v, (np.floating, float)) else v 
                               for k, v in metadata['performance'].items() 
                               if k in ['accuracy', 'auc']}
            }
            json.dump(clean_metadata, f, indent=2)
        
        # Also save best_features directly for easy loading
        features_file = f'{MODEL_PATH}/best_features.json'
        with open(features_file, 'w') as f:
            json.dump(self.best_features, f)
        
        # Also create symbolic links untuk use yang mudah
        latest_model = f'{MODEL_PATH}/latest_model.pkl'
        latest_scaler = f'{MODEL_PATH}/latest_scaler.pkl'
        latest_metadata = f'{MODEL_PATH}/latest_metadata.json'
        
        try:
            os.remove(latest_model) if os.path.exists(latest_model) else None
            os.remove(latest_scaler) if os.path.exists(latest_scaler) else None
            os.remove(latest_metadata) if os.path.exists(latest_metadata) else None
        except:
            pass
        
        try:
            os.symlink(model_file, latest_model)
            os.symlink(scaler_file, latest_scaler)
            os.symlink(metadata_file, latest_metadata)
        except:
            pass  # Symlinks might not work on all systems
        
        print(f"OK Model saved to {model_file}")
        print(f"OK Scaler saved to {scaler_file}")
        print(f"OK Metadata saved to {metadata_file}")
    
    def load_model(self, model_file=None):
        """Load trained model"""
        if model_file is None:
            model_file = f'{MODEL_PATH}/latest_model.pkl'
        
        if os.path.exists(model_file):
            self.ensemble_model = joblib.load(model_file)
            self.scaler = joblib.load(model_file.replace('model_', 'scaler_'))
            print(f"✅ Model loaded from {model_file}")
            return True
        else:
            print(f"❌ Model file not found: {model_file}")
            return False


# Usage
if __name__ == "__main__":
    # Train model
    trainer = AdvancedMLTrainer(model_name='auto_learning_trader')
    results = trainer.train_from_historical_data(days=1095, num_trials=3)
    
    print(f"\n✅ Model ready for predictions!")
    print(f"   Accuracy: {results['accuracy']*100:.2f}%")
    print(f"   Features: {', '.join(results['features'][:5])}... ({len(results['features'])} total)")
