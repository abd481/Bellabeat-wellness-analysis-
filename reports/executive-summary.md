# Bellabeat Wellness Data Analysis — Case Study

**Prepared by:** Data Analytics Team  
**Date:** July 2026  
**Status:** Internal — Confidential  

---

## Problem Statement

Bellabeat, a wellness technology company, wanted to understand how its users engage with their devices daily. Despite having activity, sleep, and calorie data, the product team lacked a cohesive view of user behaviour patterns — specifically: *Who are our users? How active are they really? And what drives their wellness outcomes?*

This analysis answers three core questions:

1. **How are users distributed by activity level?**
2. **What drives calorie burn — steps or intensity?**
3. **How does daytime activity relate to sleep quality?**

---

## Data & Methodology

| Metric | Detail |
|---|---|
| **Source** | Fitbit wearable devices (33 users) |
| **Period** | April 12 – May 12, 2016 (31 days) |
| **Records** | 940 daily activity logs, 413 sleep-logged days |
| **Users with sleep data** | 24 of 33 |
| **Key datasets** | Daily steps, activity minutes (sedentary/light/very), calories, sleep duration |

**Method:** Per-user averages were calculated across all tracked days. Users were grouped into standard activity categories (Sedentary through Highly Active) based on mean daily steps. Correlations were computed at the day level (940 observations) for statistical robustness.

**Limitation:** 33 users is a small sample. Fitbit users may skew more health-conscious than the general population. Sleep data covers only 24 users. Findings are directional, not definitive.

---

## Key Findings

### Finding 1: 79% of users are below 10,000 steps/day

> Only 21% of users reach "Active" or "Highly Active" thresholds. The largest segments are Low Active (27%) and Somewhat Active (27%). This means the majority of Bellabeat's users own a wellness device but are not meeting basic activity benchmarks.

For context: CDC guidelines recommend adults aim for 10,000 steps/day. Fitbit's own internal data reports ~60% of their users fall below this mark. Bellabeat's 79% suggests a less active user base — and a larger opportunity.

### Finding 2: Activity intensity predicts calories better than step volume

> Steps correlate with calories at r = 0.59. But active minutes correlate at r = 0.62. The relationship flattens noticeably above 15,000 steps — beyond that point, additional steps yield diminishing calorie returns.

This matters because Bellabeat currently emphasises step count as a primary metric. The data suggests shifting focus to "active minutes" would be more aligned with actual wellness outcomes.

### Finding 3: Sedentary time is linked to shorter sleep

> The strongest signal in the dataset: a -0.60 correlation between daily sedentary minutes and sleep duration. Users who sit more during the day sleep fewer hours at night — regardless of their activity level.

This is the most actionable finding. No major wellness competitor currently connects activity nudges to sleep outcomes in a single product narrative.

### Finding 4: The "Highly Active" segment is too small to analyse

> Only 2 of 33 users qualify as Highly Active (≥12,500 steps/day). This is insufficient for any statistically meaningful subgroup analysis. Any conclusions about top performers should be deferred until sample size increases.

---

## Recommendations

### 1. Launch a "Move for Sleep" feature

Connect daytime activity tracking with sleep insights. Users who hit daily movement targets get sleep quality feedback the next morning. Messaging: *"Move more today, sleep better tonight."*

**Evidence:** r = -0.60 between sedentary minutes and sleep duration. This is the strongest correlation in the data and a unique product angle.

### 2. Shift primary metric from steps to active minutes

Change the home-screen metric from step count to "Active Minutes." Add intensity-based goals alongside step targets (e.g., "15 very active minutes today").

**Evidence:** Active minutes (r = 0.62) outperform steps (r = 0.59) for calorie prediction. Intensity drives outcomes more than volume.

### 3. Build segment-specific engagement flows

Target the 55% of users in Low/Somewhat Active with gradual goals starting at 5,000 steps/day. Use streak tracking and gentle reminders rather than aggressive targets.

**Evidence:** 79% of users below 10k steps. The largest segments (Low Active + Somewhat Active = 55%) are already device-engaged but underperforming on activity.

### 4. Investigate missing sleep drivers

The -0.60 correlation leaves ~64% of sleep variance unexplained. Follow up with stress, screen-time, and caffeine data to build a more complete sleep model.

**Evidence:** Steps alone do not predict sleep (r = -0.19). Sedentary time explains some variance, but most drivers remain unknown.

---

## Expected Impact

| Action | Target Segment | Estimated Reach |
|---|---|---|
| "Move for Sleep" feature | All users with sleep tracking | 24 users (growing) |
| Active minutes pivot | All 33 users | 33 users |
| Segment-specific onboarding | Low/Somewhat Active (55%) | ~18 users |
| Sleep driver follow-up study | Sleep-tracker subset | 24 users |

---

## Next Steps

1. **Review findings** with Product & Engineering teams (this week)
2. **Prioritise top 2 recommendations** for Q3 roadmap
3. **Validate "Move for Sleep" concept** with 5–10 user interviews
4. **Expand dataset** — request a larger user sample (target: 200+ users)
5. **Explore external benchmarks** — compare Bellabeat's 79% under 10k against industry averages for context

---

*This analysis was prepared by the Data Analytics Team using Fitbit wearable data from 33 users over 31 days. For questions or access to underlying data, contact internal-analytics@bellabeat.com.*

*Confidential — For Internal Use Only*
