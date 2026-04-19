"""
Standalone Data Generator & Historical Data Simulator
Generate realistic market data tanpa perlu MEXC connection
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class HistoricalDataGenerator:
    """Generate realistic historical price data with multiple years of history"""
    
    def __init__(self, days=1095):  # Default 3 years
        self.days = days
        self.df = None
        
    def generate_realistic_ohlcv(self, symbol="BTCUSDT", start_price=30000):
        """
        Generate realistic OHLCV data using improved random walk + patterns
        """
        np.random.seed(42)  # For reproducibility
        
        # Generate hourly candles: days * 24 hours
        num_candles = self.days * 24
        dates = pd.date_range(end=datetime.now(), periods=num_candles, freq='1h')
        
        # Initialize price
        prices = [start_price]
        
        # Market regimes: bull + bear + sideways
        regime_length = num_candles // 3
        
        for i in range(1, num_candles):
            # Determine current regime
            regime = i // regime_length
            
            if regime == 0:  # Bull market
                trend = 0.0008
                volatility = 0.015
            elif regime == 1:  # Bear market
                trend = -0.0005
                volatility = 0.018
            else:  # Sideways
                trend = 0.0002
                volatility = 0.012
            
            # Random walk with trend
            returns = np.random.normal(trend, volatility)
            new_price = prices[-1] * (1 + returns)
            
            # Add mean reversion to keep price realistic
            mean_price = start_price
            mean_reversion = 0.0001 * (mean_price - new_price) / mean_price
            new_price = new_price * (1 + mean_reversion)
            
            prices.append(max(new_price, start_price * 0.5))  # Prevent negative prices
        
        prices = np.array(prices)
        
        # Generate OHLC from prices
        opens = prices
        closes = prices * (1 + np.random.normal(0, 0.01, num_candles))
        
        highs = np.maximum(opens, closes) * (1 + np.abs(np.random.normal(0, 0.008, num_candles)))
        lows = np.minimum(opens, closes) * (1 - np.abs(np.random.normal(0, 0.008, num_candles)))
        
        # Volume with patterns
        base_volume = 1000000
        volume = base_volume * (1 + np.random.exponential(0.3, num_candles))
        
        # Spike volume during price moves
        price_changes = np.abs(np.diff(np.concatenate([[start_price], closes])))
        volume = volume * (1 + price_changes / np.mean(price_changes))
        
        self.df = pd.DataFrame({
            'timestamp': dates,
            'open': opens,
            'high': highs,
            'low': lows,
            'close': closes,
            'volume': volume.astype(int),
            'symbol': symbol
        })
        
        return self.df
    
    def add_technical_indicators(self):
        """Add 15+ technical indicators untuk feature engineering"""
        if self.df is None:
            return None
        
        df = self.df.copy()
        
        # 1. RSI (Relative Strength Index)
        df['rsi'] = self._calculate_rsi(df['close'], 14)
        
        # 2. MACD
        df['macd'], df['macd_signal'], df['macd_histogram'] = self._calculate_macd(df['close'])
        
        # 3. Bollinger Bands
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = self._calculate_bollinger_bands(df['close'], 20, 2)
        df['bb_width'] = df['bb_upper'] - df['bb_lower']
        df['bb_position'] = (df['close'] - df['bb_lower']) / df['bb_width']
        
        # 4. ATR (Average True Range)
        df['atr'] = self._calculate_atr(df, 14)
        
        # 5. Volume indicators
        df['volume_ma_ratio'] = df['volume'] / df['volume'].rolling(20).mean()
        
        # 6. Price momentum
        df['momentum_5'] = df['close'].pct_change(5) * 100
        df['momentum_10'] = df['close'].pct_change(10) * 100
        df['momentum_20'] = df['close'].pct_change(20) * 100
        
        # 7. Stochastic Oscillator
        df['stoch_k'], df['stoch_d'] = self._calculate_stochastic(df, 14)
        
        # 8. CCI (Commodity Channel Index)
        df['cci'] = self._calculate_cci(df, 20)
        
        # 9. ADX (Average Directional Index)
        df['adx'] = self._calculate_adx(df, 14)
        
        # 10. Rate of Change
        df['roc'] = self._calculate_roc(df['close'], 12)
        
        # 11. OBV (On Balance Volume)
        df['obv'] = self._calculate_obv(df['close'], df['volume'])
        
        # 12. Accumulation/Distribution
        df['ad_line'] = self._calculate_ad_line(df)
        
        # Fill NaN values
        df = df.fillna(method='bfill').fillna(method='ffill')
        
        self.df = df
        return self.df
    
    # Technical Indicator Calculations
    def _calculate_rsi(self, prices, period=14):
        """RSI Calculator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """MACD Calculator"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal).mean()
        macd_histogram = macd - macd_signal
        return macd, macd_signal, macd_histogram
    
    def _calculate_bollinger_bands(self, prices, period=20, std_dev=2):
        """Bollinger Bands Calculator"""
        middle = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        return upper, middle, lower
    
    def _calculate_atr(self, df, period=14):
        """ATR Calculator"""
        df['tr'] = np.maximum(
            df['high'] - df['low'],
            np.maximum(
                np.abs(df['high'] - df['close'].shift()),
                np.abs(df['low'] - df['close'].shift())
            )
        )
        atr = df['tr'].rolling(window=period).mean()
        return atr
    
    def _calculate_stochastic(self, df, period=14):
        """Stochastic Oscillator"""
        low_min = df['low'].rolling(window=period).min()
        high_max = df['high'].rolling(window=period).max()
        k = 100 * (df['close'] - low_min) / (high_max - low_min)
        d = k.rolling(window=3).mean()
        return k, d
    
    def _calculate_cci(self, df, period=20):
        """CCI Calculator"""
        tp = (df['high'] + df['low'] + df['close']) / 3
        sma = tp.rolling(window=period).mean()
        mad = tp.rolling(window=period).apply(lambda x: (x - x.mean()).abs().mean())
        cci = (tp - sma) / (0.015 * mad)
        return cci
    
    def _calculate_adx(self, df, period=14):
        """ADX Calculator (simplified)"""
        high_diff = df['high'].diff()
        low_diff = -df['low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        tr = np.maximum(
            df['high'] - df['low'],
            np.maximum(
                np.abs(df['high'] - df['close'].shift()),
                np.abs(df['low'] - df['close'].shift())
            )
        )
        
        atr = tr.rolling(period).mean()
        plus_di = 100 * (plus_dm.rolling(period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(period).mean() / atr)
        
        di_diff = np.abs(plus_di - minus_di)
        di_sum = plus_di + minus_di
        di_ratio = di_diff / di_sum
        adx = di_ratio.rolling(period).mean() * 100
        
        return adx
    
    def _calculate_roc(self, prices, period=12):
        """Rate of Change"""
        return ((prices - prices.shift(period)) / prices.shift(period)) * 100
    
    def _calculate_obv(self, close, volume):
        """On Balance Volume"""
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()
        return obv
    
    def _calculate_ad_line(self, df):
        """Accumulation/Distribution Line"""
        clv = ((df['close'] - df['low']) - (df['high'] - df['close'])) / (df['high'] - df['low'])
        ad = (clv * df['volume']).cumsum()
        return ad
    
    def generate_signals(self):
        """Generate trading signals sebagai target untuk ML model"""
        if self.df is None:
            return None
        
        df = self.df.copy()
        
        # Initialize signals array with same length as df
        signals = [0] * len(df)
        
        # Identify profitable setup berdasarkan kondisi multi-indikator
        # Use adaptive lookback/lookahead based on data size
        lookback = min(50, max(5, len(df) // 4))
        lookahead = min(20, max(3, len(df) // 5))
        
        # Only process middle section with enough context
        if len(df) > (lookback + lookahead + 10):
            for i in range(lookback, len(df) - lookahead):
                rsi = df.iloc[i]['rsi']
                macd_hist = df.iloc[i]['macd_histogram']
                bb_pos = df.iloc[i]['bb_position']
                volume_ratio = df.iloc[i]['volume_ma_ratio']
                
                # Combination of indicators
                long_signal = (rsi < 40) and (macd_hist < 0) and (volume_ratio > 1.2)
                short_signal = (rsi > 60) and (macd_hist > 0) and (volume_ratio > 1.2)
                
                # Check if signal was profitable (look ahead periods)
                future_price = df.iloc[i+lookahead]['close']
                current_price = df.iloc[i]['close']
                
                if long_signal:
                    profit = (future_price - current_price) / current_price
                    is_profitable = 1 if profit > 0.02 else 0  # 2% threshold
                elif short_signal:
                    profit = (current_price - future_price) / current_price
                    is_profitable = 1 if profit > 0.02 else 0
                else:
                    is_profitable = 0
                
                signals[i] = is_profitable
        
        df['signal'] = signals
        df['outcome'] = (df['signal'] == 1).astype(int)
        
        self.df = df
        return self.df
    
    def export_to_csv(self, filename='historical_data.csv'):
        """Export data ke CSV untuk analysis"""
        if self.df is not None:
            self.df.to_csv(filename, index=False)
            print(f"✅ Data exported to {filename}")
        return self.df


# Usage example
if __name__ == "__main__":
    print("🔄 Generating 3 years of historical market data...")
    generator = HistoricalDataGenerator(days=1095)  # 3 years
    
    # Generate OHLCV
    generator.generate_realistic_ohlcv("BTCUSDT", start_price=30000)
    print(f"✅ Generated {len(generator.df)} hourly candles")
    
    # Add indicators
    generator.add_technical_indicators()
    print(f"✅ Added 15+ technical indicators")
    
    # Generate signals
    generator.generate_signals()
    print(f"✅ Generated trading signals (outcomes)")
    
    # Show summary
    print(f"\n📊 Data Summary:")
    print(f"   Timeframe: {generator.df['timestamp'].min()} to {generator.df['timestamp'].max()}")
    print(f"   Price range: ${generator.df['close'].min():.2f} - ${generator.df['close'].max():.2f}")
    print(f"   Profitable signals: {generator.df['outcome'].sum()} / {len(generator.df)}")
    print(f"   Win rate: {generator.df['outcome'].mean()*100:.2f}%")
    
    # Export
    generator.export_to_csv('ml_training_data.csv')
