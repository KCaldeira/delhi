# Delhi Temperature Sequence Analysis

This project analyzes temperature data from Delhi to identify sequences of the hottest days using various time window approaches.

## Overview

The analysis focuses on identifying extreme temperature periods in Delhi using a CSV dataset containing daily temperature measurements. The project provides tools for single-day analysis, moving window analysis, and weighted ranking across multiple time scales.

## Data

The analysis uses `Delhi_dailymean_summary.csv` which contains daily temperature data with the following columns:
- `year`, `month`, `day`: Date components
- `T`: Daily mean temperature (°C)
- `Twet`: Daily mean wet bulb temperature (°C)
- `RH`: Relative humidity (%)

## Scripts

### 1. `hottest_days.py`

Identifies and displays the 20 hottest individual days in the dataset.

**Usage:**
```bash
python hottest_days.py
```

**Output:**
- Ranked table of the 20 hottest days
- Shows date, temperature, wet bulb temperature, and humidity
- Sorted by maximum daily temperature

### 2. `moving_window_analysis.py`

Analyzes N-day moving windows to find periods with the highest minimum or mean temperatures across consecutive days.

**Usage:**
```bash
# Default: 7-day window, sorted by temperature (minimum values)
python moving_window_analysis.py

# Find periods with highest minimum temperatures
python moving_window_analysis.py --window-size 7 --variable 'T' --top-n 20

# Find periods with highest mean temperatures
python moving_window_analysis.py --window-size 7 --variable 'T' --top-n 20 --use-mean

# Short form arguments
python moving_window_analysis.py -w 5 -v T -n 20 -m
```

**Parameters:**
- `--window-size, -w`: Size of moving window in days (default: 7)
- `--variable, -v`: Variable to analyze - 'T', 'Twet', or 'T+Twet' (default: 'T')
- `--top-n, -n`: Number of top periods to display (default: 20)
- `--csv-file, -f`: Path to CSV file (default: 'Delhi_dailymean_summary.csv')
- `--use-mean, -m`: Use mean values instead of minimum values for ranking

**Output:**
- Table showing start date, end date, min/mean T, and min/mean Twet for each period
- Periods ranked by highest minimum or mean values of the selected variable

### 3. `weighted_day_ranking.py`

Performs comprehensive analysis across multiple window sizes to identify days that consistently appear in extreme temperature periods.

**Usage:**
```bash
# Analyze window sizes 1 through 15
python weighted_day_ranking.py --max-window-size 15

# Analyze only larger window sizes (7 to 30 days)
python weighted_day_ranking.py --min-window-size 7 --max-window-size 30

# Analyze wet bulb temperature with custom parameters
python weighted_day_ranking.py --nmax 20 -v Twet -d 100

# Full parameter specification
python weighted_day_ranking.py --min-window-size 1 --max-window-size 7 --top-days 25 --top-periods 50 --variable 'Twet'
```

**Parameters:**
- `--min-window-size, --nmin`: Minimum window size (default: 1)
- `--max-window-size, --nmax`: Maximum window size (required)
- `--variable, -v`: Variable to analyze - 'T', 'Twet', or 'T+Twet' (default: 'T')
- `--top-periods, -p`: Number of top periods per window size (default: 20)
- `--top-days, -d`: Number of top days to display in final ranking (default: 50)
- `--csv-file, -f`: Path to CSV file (default: 'Delhi_dailymean_summary.csv')

**Scoring Method:**
- For each window size (min to max), finds the top N extreme periods
- Each day in a period receives weighted points based on the period's rank:
  - 1st place period: 1.0 points per day
  - 2nd place period: 0.5 points per day
  - 3rd place period: 0.33 points per day
  - etc.
- Sums all weighted scores for each day across all window sizes
- Ranks days by total accumulated score

**Output:**
- Ranked list of days with highest weighted scores
- Shows total score and normalized score for each day
- Identifies days that consistently appear in extreme periods across different time scales

## Installation

1. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Linux/Mac
# or
.venv\Scripts\activate     # On Windows
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Requirements

The project requires:
- pandas==2.3.2

## Example Analyses

### Find the hottest single days:
```bash
python hottest_days.py
```

### Find the hottest 7-day periods (minimum temperatures):
```bash
python moving_window_analysis.py --window-size 7
```

### Find the hottest 7-day periods (mean temperatures):
```bash
python moving_window_analysis.py --window-size 7 --use-mean
```

### Find days with consistently high wet bulb temperatures:
```bash
python weighted_day_ranking.py --max-window-size 15 --variable Twet
```

### Focus on longer-term patterns (weekly to monthly):
```bash
python weighted_day_ranking.py --min-window-size 7 --max-window-size 30
```

### Compare different window sizes for temperature:
```bash
python moving_window_analysis.py -w 3   # 3-day periods (minimum)
python moving_window_analysis.py -w 14  # 2-week periods (minimum)
python moving_window_analysis.py -w 30  # Monthly periods (minimum)

# Using mean values instead
python moving_window_analysis.py -w 7 -m   # 7-day periods (mean)
python moving_window_analysis.py -w 14 -m  # 2-week periods (mean)
```

## Key Findings

- The hottest single day recorded was June 17, 2024 (40.01°C)
- The most sustained hot period was June 13-19, 2024 (7-day minimum: 37.45°C)
- 2024 dominated the hottest day rankings with 15 of the top 20 individual days
- June consistently shows the highest dry bulb temperatures
- July shows the highest wet bulb temperatures, indicating humid heat

## Future Extensions

The framework is designed to be extensible for:
- Different time window sizes and overlap patterns
- Additional meteorological variables
- Seasonal analysis
- Trend analysis over multiple years
- Comparison with other cities or datasets