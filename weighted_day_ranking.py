import pandas as pd
import argparse
from collections import defaultdict
from datetime import datetime

def analyze_moving_window_silent(csv_file, window_size, sort_variable='T', top_n=20):
    """
    Silent version of moving window analysis that returns results without printing.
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
        min_T = window_data['T'].min()
        min_Twet = window_data['Twet'].min()
        min_sort_var = window_data[sort_variable].min()

        # Get all dates in this window
        dates_in_window = window_data['date'].tolist()

        results.append({
            'start_date': start_date,
            'end_date': end_date,
            'min_T': min_T,
            'min_Twet': min_Twet,
            'min_sort_var': min_sort_var,
            'dates_in_window': dates_in_window
        })

    # Convert to DataFrame and sort by the sorting variable (descending)
    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values('min_sort_var', ascending=False).reset_index(drop=True)

    # Get top N periods
    top_periods = results_df.head(top_n)

    return top_periods

def calculate_weighted_day_scores(csv_file, min_window_size, max_window_size, variable='T', top_n=20):
    """
    Calculate weighted scores for each day across multiple window sizes.
    """
    day_scores = defaultdict(float)

    print(f"Running analysis for window sizes {min_window_size} to {max_window_size}...")

    # Run analysis for each window size
    for window_size in range(min_window_size, max_window_size + 1):
        print(f"Processing window size {window_size}...")

        # Get top periods for this window size
        top_periods = analyze_moving_window_silent(
            csv_file=csv_file,
            window_size=window_size,
            sort_variable=variable,
            top_n=top_n
        )

        # Add weighted scores for each day in each period
        for rank, (_, period) in enumerate(top_periods.iterrows(), 1):
            weight = 1.0 / rank  # 1st place = 1.0, 2nd = 0.5, 3rd = 0.33, etc.

            # Add score to each day in this period
            for date in period['dates_in_window']:
                day_scores[date] += weight

    return day_scores

def display_top_days(day_scores, top_n=50):
    """
    Display the top-ranked days by total weighted score.
    """
    # Convert to list of tuples and sort by score (descending)
    sorted_days = sorted(day_scores.items(), key=lambda x: x[1], reverse=True)

    print(f"\nTop {top_n} days by weighted ranking score:")
    print("=" * 60)
    print(f"{'Rank':<4} {'Date':<12} {'Total Score':<12} {'Normalized Score'}")
    print("-" * 60)

    max_score = sorted_days[0][1] if sorted_days else 1

    for i, (date, score) in enumerate(sorted_days[:top_n], 1):
        normalized_score = score / max_score
        print(f"{i:<4} {date.strftime('%Y-%m-%d'):<12} {score:<12.3f} {normalized_score:<.3f}")

    return sorted_days[:top_n]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Calculate weighted day rankings across multiple window sizes')
    parser.add_argument('--min-window-size', '--nmin', type=int, default=1,
                       help='Minimum window size (default: 1)')
    parser.add_argument('--max-window-size', '--nmax', type=int, required=True,
                       help='Maximum window size (required)')
    parser.add_argument('--variable', '-v', choices=['T', 'Twet', 'T+Twet'], default='T',
                       help='Variable to use for analysis: T, Twet, or T+Twet (default: T)')
    parser.add_argument('--top-periods', '-p', type=int, default=20,
                       help='Number of top periods to consider for each window size (default: 20)')
    parser.add_argument('--top-days', '-d', type=int, default=50,
                       help='Number of top days to display in final ranking (default: 50)')
    parser.add_argument('--csv-file', '-f', default='Delhi_dailymean_summary.csv',
                       help='Path to the CSV file (default: Delhi_dailymean_summary.csv)')

    args = parser.parse_args()

    print(f"Analyzing weighted day rankings for window sizes {args.min_window_size} to {args.max_window_size}")
    print(f"Using variable: {args.variable}")
    print(f"Top {args.top_periods} periods per window size")
    print()

    # Calculate weighted scores
    day_scores = calculate_weighted_day_scores(
        csv_file=args.csv_file,
        min_window_size=args.min_window_size,
        max_window_size=args.max_window_size,
        variable=args.variable,
        top_n=args.top_periods
    )

    # Display results
    top_days = display_top_days(day_scores, top_n=args.top_days)

    print(f"\nTotal unique days with scores: {len(day_scores)}")
    print(f"Analysis complete!")