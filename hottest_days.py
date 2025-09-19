import pandas as pd

# Read the CSV file
df = pd.read_csv('Delhi_dailymean_summary.csv')

# Create a date column for easier reading
df['date'] = pd.to_datetime(df[['year', 'month', 'day']])

# Sort by temperature (T column) in descending order and get top 20
hottest_days = df.nlargest(20, 'T')

# Display the results in a clean format
print("20 Hottest Days in Delhi:")
print("=" * 60)
print(f"{'Rank':<4} {'Date':<12} {'Temperature (°C)':<15} {'Wet Bulb (°C)':<13} {'Humidity (%)'}")
print("-" * 60)

for i, (_, row) in enumerate(hottest_days.iterrows(), 1):
    print(f"{i:<4} {row['date'].strftime('%Y-%m-%d'):<12} {row['T']:<15.2f} {row['Twet']:<13.2f} {row['RH']:<.1f}")