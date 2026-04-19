import numpy as np
import pandas as pd
import sqlite3
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
import joblib
import os
from datetime import datetime

MODEL_PATH = 'ml_models'
os.makedirs(MODEL_PATH, exist_ok=True)

class MLTradingModel:
    def __init__(self, db_path='trading_bot.db'):
        self.db_path = db_path
        self.model = None
        self.scaler = StandardScaler()
        self.model_version = 1
        self.min_samples = 20  # Minimum trades untuk train
        
    def load_trades_from_db(self):
        """Load completed trades from database"""
        conn = sqlite3.connect(self.db_path)
        query = '''
        SELECT rsi, macd_histogram, volume_spike, confluence, score,
               ml_probability, pnl, pnl_percent, direction, signal_strength
        FROM trades 
        WHERE status = 'closed' AND pnl IS NOT NULL
        ORDER BY exit_time DESC
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        if df.empty:
            return None
        
        # Create binary outcome (1 = profitable, 0 = loss)
        df['outcome'] = (df['pnl'] > 0).astype(int)
        
        return df
    
    def prepare_features(self, df):
        """Prepare enhanced features for ML model"""
        # Handle missing values
        df = df.fillna(df.mean())
        
        # Original features
        feature_cols = ['rsi', 'macd_histogram', 'volume_spike', 'confluence', 'score']
        
        # Enhanced feature engineering
        df['rsi_strength'] = df['rsi'].apply(lambda x: 1 if x > 70 else (-1 if x < 30 else 0))
        df['macd_momentum'] = df['macd_histogram'].apply(lambda x: 1 if x > 0 else -1)
        df['confluence_power'] = df['confluence'] / 10  # Normalize to 0-1 range
        df['signal_quality'] = (df['score'] / 100) * (df['confluence'] / 10)  # Combined score
        df['volume_strength'] = df['volume_spike'].apply(lambda x: min(x, 2) / 2)  # Cap at 2.0, normalize
        
        # Add interaction features
        df['rsi_macd'] = df['rsi'] * df['macd_momentum']
        df['score_confluence'] = df['score'] * df['confluence_power']
        
        enhanced_features = feature_cols + [
            'rsi_strength', 'macd_momentum', 'confluence_power',
            'signal_quality', 'volume_strength', 'rsi_macd', 'score_confluence'
        ]
        
        X = df[enhanced_features].values
        y = df['outcome'].values
        
        return X, y, enhanced_features
    
    def train_model(self):
        """Train advanced ML model dengan ensemble learning"""
        df = self.load_trades_from_db()
        
        if df is None or len(df) < self.min_samples:
            print(f"⚠️ Insufficient data for training. Need {self.min_samples}, have {len(df) if df is not None else 0}")
            return False
        
        X, y, feature_cols = self.prepare_features(df)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data for better validation
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Create ensemble: Random Forest + Gradient Boosting
        rf_model = RandomForestClassifier(
            n_estimators=150,
            max_depth=12,
            min_samples_split=3,
            min_samples_leaf=1,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'  # Handle imbalanced dataset
        )
        
        gb_model = GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=5,
            min_samples_split=3,
            min_samples_leaf=1,
            subsample=0.8,
            random_state=42
        )
        
        # Voting ensemble
        self.model = VotingClassifier(
            estimators=[('rf', rf_model), ('gb', gb_model)],
            voting='soft'
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        
        # Evaluate on test set
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, X_scaled, y, cv=5)
        cv_mean = cv_scores.mean()
        
        # Save model
        self.model_version += 1
        model_file = os.path.join(MODEL_PATH, f'model_v{self.model_version}.pkl')
        scaler_file = os.path.join(MODEL_PATH, f'scaler_v{self.model_version}.pkl')
        joblib.dump(self.model, model_file)
        joblib.dump(self.scaler, scaler_file)
        
        print(f"✅ Model v{self.model_version} trained on {len(df)} trades")
        print(f"   Training accuracy: {train_score:.2%}")
        print(f"   Test accuracy: {test_score:.2%}")
        print(f"   CV mean accuracy: {cv_mean:.2%}")
        print(f"   Win rate in data: {y.mean():.2%}")
        print(f"   Ensemble: RandomForest + GradientBoosting")
        
        return True
        model_file = os.path.join(MODEL_PATH, f'model_v{self.model_version}.pkl')
        scaler_file = os.path.join(MODEL_PATH, f'scaler_v{self.model_version}.pkl')
        joblib.dump(self.model, model_file)
        joblib.dump(self.scaler, scaler_file)
        
        # Evaluate
        train_score = self.model.score(X_scaled, y)
        
        print(f"✅ Model v{self.model_version} trained on {len(df)} trades")
        print(f"   Training accuracy: {train_score:.2%}")
        print(f"   Win rate in data: {y.mean():.2%}")
        
        return True
    
    def predict_win_probability(self, signal_data):
        """Predict win probability for a signal"""
        if self.model is None:
            self.load_latest_model()
        
        if self.model is None:
            # Fallback: return score-based probability
            score = signal_data.get('score', 50)
            return min(1.0, max(0.5, score / 100))  # 50-100% probability
        
        # Extract features
        features = np.array([[
            signal_data.get('rsi', 50),
            signal_data.get('macd_histogram', 0),
            signal_data.get('volume_spike', 1.0),
            signal_data.get('confluence', 4),
            signal_data.get('score', 50)
        ]])
        
        # Scale
        features_scaled = self.scaler.transform(features)
        
        # Predict probability
        prob = self.model.predict_proba(features_scaled)[0][1]
        
        return prob
    
    def load_latest_model(self):
        """Load latest trained model"""
        model_files = os.listdir(MODEL_PATH)
        if not model_files:
            return False
        
        # Get latest version
        versions = [int(f.split('_v')[1].split('.')[0]) for f in model_files if f.startswith('model_')]
        if not versions:
            return False
        
        latest_version = max(versions)
        model_file = os.path.join(MODEL_PATH, f'model_v{latest_version}.pkl')
        scaler_file = os.path.join(MODEL_PATH, f'scaler_v{latest_version}.pkl')
        
        if os.path.exists(model_file) and os.path.exists(scaler_file):
            self.model = joblib.load(model_file)
            self.scaler = joblib.load(scaler_file)
            self.model_version = latest_version
            return True
        
        return False
    
    def get_feature_importance(self):
        """Get feature importance from model"""
        if self.model is None:
            return {}
        
        features = ['rsi', 'macd_histogram', 'volume_spike', 'confluence', 'score']
        importance = self.model.feature_importances_
        
        return {features[i]: float(importance[i]) for i in range(len(features))}
    
    def analyze_signals(self):
        """Analyze historical signals to find best patterns"""
        df = self.load_trades_from_db()
        
        if df is None or len(df) < 10:
            return None
        
        # Group by signal direction (BUY/SELL based on direction)
        results = {}
        
        for direction in df['direction'].unique():
            dir_df = df[df['direction'] == direction]
            
            # Group by confluence level
            for conf in sorted(dir_df['confluence'].unique()):
                conf_df = dir_df[dir_df['confluence'] == conf]
                
                if len(conf_df) < 3:
                    continue
                
                signal_key = f"{direction}_conf_{conf}"
                
                wins = len(conf_df[conf_df['outcome'] == 1])
                losses = len(conf_df[conf_df['outcome'] == 0])
                wr = wins / len(conf_df) * 100
                
                results[signal_key] = {
                    'total': len(conf_df),
                    'wins': wins,
                    'losses': losses,
                    'win_rate': wr,
                    'avg_pnl': conf_df['pnl'].mean(),
                    'best_pnl': conf_df['pnl'].max(),
                    'worst_pnl': conf_df['pnl'].min(),
                    'avg_rsi': conf_df['rsi'].mean()
                }
        
        return results


class LearningEngine:
    """Real-time learning from trades"""
    
    def __init__(self, db_path='trading_bot.db'):
        self.db_path = db_path
        self.ml_model = MLTradingModel(db_path)
        self.last_train_trades = 0
        self.train_interval = 5  # Train setiap 5 trades
        
    def on_trade_closed(self, trade_id):
        """Called when a trade is closed - trigger learning"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count total closed trades
        cursor.execute('SELECT COUNT(*) FROM trades WHERE status = "closed"')
        total_closed = cursor.fetchone()[0]
        conn.close()
        
        # Train if threshold reached
        if total_closed % self.train_interval == 0 and total_closed > self.last_train_trades:
            self.ml_model.train_model()
            self.last_train_trades = total_closed
            return True
        
        return False
    
    def get_learning_report(self):
        """Generate learning report"""
        df = self.ml_model.load_trades_from_db()
        
        if df is None or len(df) == 0:
            return None
        
        report = {
            'total_trades': len(df),
            'wins': len(df[df['outcome'] == 1]),
            'losses': len(df[df['outcome'] == 0]),
            'win_rate': f"{(df['outcome'].mean() * 100):.1f}%",
            'total_pnl': f"${df['pnl'].sum():.2f}",
            'avg_pnl_per_trade': f"${df['pnl'].mean():.2f}",
            'best_trade': f"${df['pnl'].max():.2f}",
            'worst_trade': f"${df['pnl'].min():.2f}",
            'model_version': self.ml_model.model_version,
            'feature_importance': self.ml_model.get_feature_importance(),
            'signal_analysis': self.ml_model.analyze_signals()
        }
        
        return report


# Global instance
learning_engine = LearningEngine()
