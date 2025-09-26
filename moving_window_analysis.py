import pandas as pd
import argparse

def analyze_moving_window(csv_file, window_size=7, sort_variable='T', top_n=20, use_mean=False):
    """
    Analyze N-day moving windows to find periods with highest minimum or mean values.

    Parameters:
    csv_file: Path to the CSV file
    window_size: Size of the moving window in days
    sort_variable: Variable to use for calculation and sorting ('T', 'Twet', or 'T+Twet')
    top_n: Number of top periods to display
    use_mean: If True, use mean values instead of minimum values for ranking
    """
    # Read the CSV file
    df = pd.read_csv(csv_file)

    # Create a date column and sort by date
    df['date'] = pd.to_datetime(df[['year', 'month', 'day']])
    df = df.sort_values('date').reset_index(drop=True)

    # Add combined heat stress metric if needed
    if sort_variable == 'T+Twet':
        df['T+Twet'] = df['T'] + df['Twet']

    # Initialize lists to store results
    results = []

    # Iterate through the dataset with moving window
    for i in range(len(df) - window_size + 1):
        window_data = df.iloc[i:i+window_size]

        start_date = window_data['date'].iloc[0]
        end_date = window_data['date'].iloc[-1]

        if use_mean:
            val_T = window_data['T'].mean()
            val_Twet = window_data['Twet'].mean()
            val_sort_var = window_data[sort_variable].mean()
        else:
            val_T = window_data['T'].min()
            val_Twet = window_data['Twet'].min()
            val_sort_var = window_data[sort_variable].min()

        # Add combined metric if needed
        if sort_variable == 'T+Twet':
            if use_mean:
                val_combined = window_data['T+Twet'].mean()
            else:
                val_combined = window_data['T+Twet'].min()
        else:
            val_combined = None

        results.append({
            'start_date': start_date,
            'end_date': end_date,
            'val_T': val_T,
            'val_Twet': val_Twet,
            'val_sort_var': val_sort_var,
            'val_combined': val_combined
        })

    # Convert to DataFrame and sort by the sorting variable (descending)
    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values('val_sort_var', ascending=False).reset_index(drop=True)

    # Get top N periods
    top_periods = results_df.head(top_n)

    # Display results
    metric_type = "mean" if use_mean else "minimum"
    print(f"Top {top_n} {window_size}-day periods with highest {metric_type} {sort_variable} values:")
    print("=" * 90)

    metric_abbrev = "Mean" if use_mean else "Min"
    if sort_variable == 'T+Twet':
        print(f"{'Rank':<4} {'Start Date':<12} {'End Date':<12} {f'{metric_abbrev} T (°C)':<10} {f'{metric_abbrev} Twet (°C)':<12} {f'{metric_abbrev} T+Twet (°C)':<15}")
    else:
        print(f"{'Rank':<4} {'Start Date':<12} {'End Date':<12} {f'{metric_abbrev} T (°C)':<10} {f'{metric_abbrev} Twet (°C)':<12} {f'{metric_abbrev} {sort_variable} (°C)':<15}")

    print("-" * 90)

    for i, (_, row) in enumerate(top_periods.iterrows(), 1):
        print(f"{i:<4} {row['start_date'].strftime('%Y-%m-%d'):<12} {row['end_date'].strftime('%Y-%m-%d'):<12} "
              f"{row['val_T']:<10.2f} {row['val_Twet']:<12.2f} {row['val_sort_var']:<15.2f}")

    return top_periods

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Analyze N-day moving windows for temperature data')
    parser.add_argument('--window-size', '-w', type=int, default=7,
                       help='Size of the moving window in days (default: 7)')
    parser.add_argument('--variable', '-v', choices=['T', 'Twet', 'T+Twet'], default='T',
                       help='Variable to use for calculation and sorting: T, Twet, or T+Twet (default: T)')
    parser.add_argument('--top-n', '-n', type=int, default=20,
                       help='Number of top periods to display (default: 20)')
    parser.add_argument('--csv-file', '-f', default='Delhi_dailymean_summary.csv',
                       help='Path to the CSV file (default: Delhi_dailymean_summary.csv)')
    parser.add_argument('--use-mean', '-m', action='store_true',
                       help='Use mean values instead of minimum values for ranking')

    args = parser.parse_args()

    results = analyze_moving_window(
        csv_file=args.csv_file,
        window_size=args.window_size,
        sort_variable=args.variable,
        top_n=args.top_n,
        use_mean=args.use_mean
    )