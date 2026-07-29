# Bellabeat Wellness Data Analysis

A data-driven case study exploring how Fitbit users engage with activity, sleep, and calorie metrics — and what drives real wellness outcomes.

## Overview

- **33 Fitbit users** tracked over **31 days** (Apr 12 – May 12, 2016)
- **940 daily activity logs**, **413 sleep-logged days** (24 users)
- Analysis covers step volume, activity intensity, sleep duration, and calorie burn

## Data

Raw Fitbit CSVs from [Kaggle](https://www.kaggle.com/datasets/arashnic/fitbit) — download and place them in `data/` before running scripts.

## Key Findings

| Finding | Signal |
|---|---|
| 79% of users fall below 10,000 daily steps | Only 21% reach Active or Highly Active |
| Active minutes (r=0.62) outperform steps (r=0.59) for calorie prediction | Intensity > volume |
| Sedentary time links to shorter sleep (r=-0.60) | Strongest correlation in the data |

## Deliverables

- [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb) — Complete analysis with markdown commentary and visualisations
- [`reports/summary.pdf`](reports/summary.pdf) — 5-slide executive presentation deck
- [`reports/dashboard.pdf`](reports/dashboard.pdf) — Single-page landscape stakeholder dashboard
- [`reports/Bellabeat_Case_Study.pdf`](reports/Bellabeat_Case_Study.pdf) — 5-page comprehensive case study report

## Project Structure

```
Bellabeat/
├── data/           # 18 Fitbit CSV datasets
├── notebooks/      # Jupyter notebook (analysis.ipynb)
├── scripts/        # Python scripts for PDF generation
├── outputs/        # Generated chart PNGs
└── reports/        # Final PDF deliverables
```

## Tools Used

`Python` `pandas` `matplotlib` `seaborn` `ReportLab` `scikit-learn`

## How to Reproduce

```bash
pip install pandas matplotlib seaborn reportlab numpy scikit-learn
python3 scripts/summary.py      # generates reports/summary.pdf
python3 scripts/dashboard.py    # generates reports/dashboard.pdf
python3 scripts/casestudy.py    # generates reports/Bellabeat_Case_Study.pdf
```
