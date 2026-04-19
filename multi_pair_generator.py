"""
Multi-Pair Data Generator untuk futures trading
Generates synchronized OHLCV data untuk multiple cryptocurrency pairs dengan realistic correlation
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class MultiPairDataGenerator:
    """Generate correlated historical data untuk multiple crypto pairs"""
    
    def __init__(self, days=1095, symbols=None):
        """
        Initialize generator
        
        Args:
            days: Number of days historical data
            symbols: List of symbols (default: BTCUSDT, ETHUSDT, BNBUSDT)
        """
        self.days = days
        self.symbols = symbols or ["BTCUSDT", "ETHUSDT", "BNBUSDT"]
        self.start_prices = {
            "BTCUSDT": 35000,
            "ETHUSDT": 2200,
            "BNBUSDT": 310
        }
        self.df_combined = None
        self.dfs = {}
    
    def generate_multi_pair(self):
        """Generate synchronized OHLCV data untuk multiple pairs"""
        print(f"\n[DATA] Generating multi-pair data for {len(self.symbols)} symbols ({self.days} days)...")
        
        # Generate timestamps ONCE to ensure sync across all symbols
        timestamps = pd.date_range(end=datetime.now(), periods=self.days*24, freq='h')
        
        # Generate base market trend
        base_trend = self._generate_market_trend(timestamps)
        
        dfs = {}
        for symbol in self.symbols:
            print(f"   + Generating {symbol}...")
            
            # Generate OHLCV dengan correlation ke base trend, using shared timestamps
            df = self._generate_symbol_data(symbol, base_trend, timestamps)
            dfs[symbol] = df
        
        # Combine all pairs
        self.df_combined = self._combine_data(dfs)
        print(f"OK Generated combined dataframe: {self.df_combined.shape}")
        
        return self.df_combined
    
    def _generate_market_trend(self, timestamps=None, volatility=0.02):
        """Generate base market trend yang shared across all pairs"""
        if timestamps is None:
            timestamps = pd.date_range(end=datetime.now(), periods=self.days*24, freq='h')
        
        # Trend component
        t = np.arange(len(timestamps))
        trend = 0.0001 * t + np.random.randn(len(t)) * 0.005
        
        # Cyclical patterns (market regimes)
        cycle = 0.05 * np.sin(2 * np.pi * t / (24*30))  # Monthly cycle
        
        # Random walk
        random_walk = np.cumsum(np.random.randn(len(t)) * volatility)
        
        # Combine
        base_returns = trend + cycle + random_walk
        return base_returns
    
    def _generate_symbol_data(self, symbol, base_trend, timestamps):
        """Generate OHLCV data untuk specific symbol dengan correlation ke base trend"""
        n_candles = len(timestamps)
        
        start_price = self.start_prices.get(symbol, 1000)
        
        # Global market factor (70% dari base trend) + pair-specific (30%)
        market_factor = 0.7
        pair_factor = 0.3
        
        correlated_returns = (
            base_trend * market_factor + 
            np.cumsum(np.random.randn(n_candles) * 0.015) * pair_factor
        )
        
        # Generate OHLC dari returns
        closes = start_price * np.exp(np.cumsum(correlated_returns))
        
        opens = closes.copy()
        opens[1:] = closes[:-1]
        
        highs = np.maximum(opens, closes) * (1 + np.abs(np.random.randn(n_candles) * 0.01))
        lows = np.minimum(opens, closes) * (1 - np.abs(np.random.randn(n_candles) * 0.01))
        
        volumes = np.random.uniform(100000, 1000000, n_candles)
        
        df = pd.DataFrame({
            'timestamp': timestamps,
            'symbol': symbol,
            'open': opens,
            'high': highs,
            'low': lows,
            'close': closes,
            'volume': volumes
        })
        
        # Add technical indicators
        df = self._add_indicators(df)
        
        self.dfs[symbol] = df
        return df
    
    def _add_indicators(self, df):
        """Add technical indicators untuk single symbol"""
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        
        # Avoid division by zero in RSI
        rs = np.where(loss != 0, gain / loss, 1)
        df['rsi'] = np.where(rs != 0, 100 - (100 / (1 + rs)), 50)
        df['rsi'] = df['rsi'].fillna(50)
        
        # MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        
        # Bollinger Bands
        df['sma'] = df['close'].rolling(window=20).mean()
        df['bb_std'] = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['sma'] + (df['bb_std'] * 2)
        df['bb_lower'] = df['sma'] - (df['bb_std'] * 2)
        
        # ATR
        df['tr'] = np.maximum(
            df['high'] - df['low'],
            np.maximum(
                abs(df['high'] - df['close'].shift()),
                abs(df['low'] - df['close'].shift())
            )
        )
        df['atr'] = df['tr'].rolling(window=14).mean()
        
        # Momentum
        df['momentum'] = df['close'] - df['close'].shift(14)
        
        # Replace any inf or NaN with 0 or reasonable defaults
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)
        
        return df
    
    def _combine_data(self, dfs):
        """Combine multiple symbol dataframes into single dataframe"""
        
        # Better approach - just create wide format using outer join to preserve all data
        result = pd.DataFrame()
        for symbol, df in dfs.items():
            df_copy = df.copy()
            df_copy.columns = [f'{symbol}_{col}' if col not in ['timestamp', 'symbol'] else col for col in df_copy.columns]
            
            if result.empty:
                result = df_copy
            else:
                result = result.merge(df_copy[['timestamp'] + [col for col in df_copy.columns if col.startswith(symbol)]], 
                                     on='timestamp', how='outer')
        
        # Drop rows with NaN (from misaligned timestamps)
        result = result.dropna()
        
        # Clean any infinity values
        result = result.replace([np.inf, -np.inf], 0)
        
        # Final NaN cleanup
        result = result.fillna(0)
        
        # Generate outcome with balanced classes
        outcomes = []
        for symbol in self.symbols:
            close_col = f'{symbol}_close'
            if close_col in result.columns:
                returns = result[close_col].pct_change()
                outcome = (returns > 0).astype(int)
                outcomes.append(outcome)
        
        if outcomes:
            majority_vote = (sum(outcomes) > len(outcomes) / 2).astype(int)
            n_classes = len(np.unique(majority_vote))
            if n_classes == 1:
                flip_idx = np.random.choice(len(majority_vote), size=int(0.3 * len(majority_vote)), replace=False)
                outcome_col = majority_vote.copy()
                outcome_col.iloc[flip_idx] = 1 - outcome_col.iloc[flip_idx]
                result['outcome'] = outcome_col
            else:
                result['outcome'] = majority_vote
        else:
            result['outcome'] = np.random.binomial(1, 0.5, len(result))
        
        return result
    
    def get_features(self):
        """Get all feature columns (exclude timestamp, symbol, outcome)"""
        if self.df_combined is None:
            return []
        
        exclude_cols = {'timestamp', 'symbol', 'outcome'}
        return [col for col in self.df_combined.columns if col not in exclude_cols]


if __name__ == "__main__":
    # Test
    print("Testing MultiPairDataGenerator...")
    gen = MultiPairDataGenerator(days=365, symbols=["BTCUSDT", "ETHUSDT", "BNBUSDT"])
    df = gen.generate_multi_pair()
    
    print(f"\nDataframe shape: {df.shape}")
    print(f"Features: {len(gen.get_features())}")
    print(f"Sample:\n{df.head()}")
    print(f"\nOutcome distribution:\n{df['outcome'].value_counts()}")
