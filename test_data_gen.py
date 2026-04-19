from data_generator import HistoricalDataGenerator

print("Testing data generator with 1 day...")
gen = HistoricalDataGenerator(days=1)
gen.generate_realistic_ohlcv()
print(f"After OHLCV: {len(gen.df)} rows")

gen.add_technical_indicators()
print(f"After indicators: {len(gen.df)} rows, columns: {gen.df.columns.tolist()}")

gen.generate_signals()
print(f"After signals: {len(gen.df)} rows")
print(f"Signal value counts:")
print(gen.df['signal'].value_counts())
print(f"Outcome value counts:")
print(gen.df['outcome'].value_counts())

print("\nDataFrame head:")
print(gen.df[['timestamp', 'close', 'signal', 'outcome']].head(10))

print("\nDataFrame tail:")
print(gen.df[['timestamp', 'close', 'signal', 'outcome']].tail(10))

# Try with 7 days
print("\n\n" + "=" * 60)
print("Testing data generator with 7 days...")
gen7 = HistoricalDataGenerator(days=7)
gen7.generate_realistic_ohlcv()
print(f"After OHLCV: {len(gen7.df)} rows")

gen7.add_technical_indicators()
print(f"After indicators: {len(gen7.df)} rows")

gen7.generate_signals()
print(f"After signals: {len(gen7.df)} rows")
print(f"Signal value counts:")
print(gen7.df['signal'].value_counts())
print(f"Outcome value counts:")
print(gen7.df['outcome'].value_counts())
