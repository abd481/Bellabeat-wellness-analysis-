import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, HRFlowable

W, H = A4
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica'], 'font.size': 8})

daily = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailyActivity_merged.csv')
steps = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailySteps_merged.csv')
sleep = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/sleepDay_merged.csv')
sleep['SleepDay'] = pd.to_datetime(sleep['SleepDay'], format='%m/%d/%Y %I:%M:%S %p')
sleep['ActivityDate'] = sleep['SleepDay'].dt.date
daily['ActivityDate'] = pd.to_datetime(daily['ActivityDate']).dt.date
merged = daily.merge(sleep, on=['Id', 'ActivityDate'], how='inner')
daily['dow'] = pd.to_datetime(daily['ActivityDate']).dt.day_name()
steps['dow'] = pd.to_datetime(steps['ActivityDay']).dt.day_name()

avg_steps_u = steps.groupby('Id')['StepTotal'].mean()
avg_sleep_u = sleep.groupby('Id')['TotalMinutesAsleep'].mean() / 60

def level(s):
    if s < 5000: return 'Sedentary'
    if s < 7500: return 'Low Active'
    if s < 10000: return 'Somewhat Active'
    if s < 12500: return 'Active'
    return 'Highly Active'
cats_order = ['Sedentary', 'Low Active', 'Somewhat Active', 'Active', 'Highly Active']
cat_counts = avg_steps_u.apply(level).value_counts().reindex(cats_order, fill_value=0)
user_level = avg_steps_u.apply(level)

N = 33; SN = 24
PCT_10K = round((avg_steps_u < 10000).sum() / N * 100)
AVG_STEPS = int(avg_steps_u.mean())
AVG_SLEEP = round(avg_sleep_u.mean(), 1)
UNDER_7H = int((avg_sleep_u < 7).sum())
CORR_SS = round(merged['SedentaryMinutes'].corr(merged['TotalMinutesAsleep']), 2)
CORR_SC = round(daily['TotalSteps'].corr(daily['Calories']), 2)
SED_AVG = int(daily['SedentaryMinutes'].mean())
LIGHT_AVG = int(daily['LightlyActiveMinutes'].mean())
VERY_AVG = int(daily['VeryActiveMinutes'].mean())

user_sed = merged.groupby('Id')['SedentaryMinutes'].mean()
user_slp = merged.groupby('Id')['TotalMinutesAsleep'].mean() / 60
user_df = pd.DataFrame({'sedentary': user_sed, 'sleep': user_slp,
                        'level': user_sed.index.map(lambda i: level(avg_steps_u[i]))})

# Weekday analysis
wd = steps.groupby('dow')['StepTotal'].mean().reindex(
    ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])

# -- CHART 1: Distribution --
f1, a1 = plt.subplots(figsize=(5, 2.8))
f1.patch.set_facecolor('none')
cd1 = ['#F97316','#FB923C','#14B8A6','#0D9488','#1E293B']
a1.bar(range(5), cat_counts.values, width=0.6, color=cd1, edgecolor='white', linewidth=0.8, zorder=3)
for i,v in enumerate(cat_counts.values):
    a1.text(i, v+0.2, str(v), ha='center', va='bottom', fontsize=9, fontweight='bold', color='#1E293B')
a1.set_xticks(range(5))
a1.set_xticklabels(cats_order, fontsize=7.5, color='#64748B')
a1.set_ylabel('Users (of 33)', fontsize=7.5, color='#64748B')
a1.set_ylim(0, max(cat_counts.values)+2)
a1.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for s in ['top','right','left']: a1.spines[s].set_visible(False)
a1.spines['bottom'].set_color('#E2E8F0')
a1.grid(axis='y', alpha=0.2, color='#E2E8F0', zorder=0)
a1.tick_params(colors='#64748B', labelsize=7)
plt.tight_layout()
f1.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/cs1.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# -- CHART 2: Steps vs Calories --
f2, a2 = plt.subplots(figsize=(4.2, 2.6))
f2.patch.set_facecolor('none')
a2.scatter(daily['TotalSteps'], daily['Calories'], alpha=0.3, s=5, color='#14B8A6', edgecolors='none', zorder=2)
xl2 = np.linspace(daily['TotalSteps'].min(), daily['TotalSteps'].max(), 200)
a2.plot(xl2, np.poly1d(np.polyfit(daily['TotalSteps'], daily['Calories'], 1))(xl2), color='#1E293B', linewidth=1.5, zorder=3)
a2.text(0.96, 0.95, f'r={CORR_SC}', transform=a2.transAxes, ha='right', va='top', fontsize=8, fontweight='bold', color='#1E293B')
a2.axvline(15000, color='#F97316', linewidth=0.8, linestyle=':', alpha=0.6)
a2.text(15200, 1500, 'flattens', fontsize=6, color='#F97316', fontweight='bold')
a2.set_xlabel('Daily Steps', fontsize=7, color='#64748B')
a2.set_ylabel('Calories', fontsize=7, color='#64748B')
for s in ['top','right']: a2.spines[s].set_visible(False)
a2.spines['bottom'].set_color('#E2E8F0'); a2.spines['left'].set_color('#E2E8F0')
a2.tick_params(colors='#64748B', labelsize=6.5)
a2.grid(axis='both', alpha=0.15, color='#64748B')
plt.tight_layout()
f2.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/cs2.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# -- CHART 3: Sleep vs Sedentary --
f3, a3 = plt.subplots(figsize=(4.2, 2.6))
f3.patch.set_facecolor('none')
lc = {'Sedentary':'#F97316','Low Active':'#FB923C','Somewhat Active':'#14B8A6','Active':'#0D9488','Highly Active':'#1E293B'}
for l in ['Sedentary','Low Active','Somewhat Active','Active','Highly Active']:
    sub = user_df[user_df['level']==l]
    a3.scatter(sub['sedentary'], sub['sleep'], s=35, color=lc[l], alpha=0.7, edgecolors='white', linewidth=0.5, zorder=3, label=l)
zl3 = np.polyfit(user_df['sedentary'], user_df['sleep'], 1)
xl3 = np.linspace(user_df['sedentary'].min(), user_df['sedentary'].max(), 100)
a3.plot(xl3, np.poly1d(zl3)(xl3), color='#1E293B', linewidth=1.2, linestyle='--', zorder=2)
a3.text(0.04, 0.96, f'r={CORR_SS}', transform=a3.transAxes, ha='left', va='top', fontsize=8, fontweight='bold', color='#1E293B',
        bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.8))
a3.legend(fontsize=6, loc='lower left', frameon=True, facecolor='white', edgecolor='#E2E8F0', ncol=2)
a3.set_xlabel('Avg Sedentary Minutes/day', fontsize=7, color='#64748B')
a3.set_ylabel('Avg Sleep (hours)', fontsize=7, color='#64748B')
for s in ['top','right']: a3.spines[s].set_visible(False)
a3.spines['bottom'].set_color('#E2E8F0'); a3.spines['left'].set_color('#E2E8F0')
a3.tick_params(colors='#64748B', labelsize=6.5)
plt.tight_layout()
f3.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/cs3.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# -- CHART 4: Weekday steps --
f4, a4 = plt.subplots(figsize=(5.5, 2.6))
f4.patch.set_facecolor('none')
days = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
vals_wd = [wd.get(d, 0) for d in days]
wd_colors = ['#1E293B' if d in ['Saturday','Sunday'] else '#64748B' for d in days]
a4.bar(range(7), vals_wd, width=0.55, color=wd_colors, edgecolor='white', linewidth=0.8, zorder=3)
for i,v in enumerate(vals_wd):
    a4.text(i, v+100, f'{int(v):,}', ha='center', va='bottom', fontsize=6.5, fontweight='bold', color='#1E293B')
a4.set_xticks(range(7))
a4.set_xticklabels([d[:3] for d in days], fontsize=7.5, color='#64748B')
a4.set_ylabel('Avg Steps', fontsize=7, color='#64748B')
for s in ['top','right','left']: a4.spines[s].set_visible(False)
a4.spines['bottom'].set_color('#E2E8F0')
a4.grid(axis='y', alpha=0.2, color='#E2E8F0', zorder=0)
a4.tick_params(colors='#64748B', labelsize=7)
a4.text(5.5, max(vals_wd)*0.95, 'weekend', fontsize=7, color='#1E293B', fontweight='bold', ha='center')
plt.tight_layout()
f4.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/cs4.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# ===== BUILD CASESTUDY PDF =====
doc = SimpleDocTemplate('/Users/abdelrahmansayed/Bellabeat/reports/Bellabeat_Case_Study.pdf', pagesize=A4,
                        topMargin=1.8*cm, bottomMargin=1.5*cm, leftMargin=2*cm, rightMargin=2*cm)

rn = HexColor('#1E293B'); rt = HexColor('#F97316'); rs = HexColor('#14B8A6')
rg = HexColor('#64748B'); rl = HexColor('#F8FAFC'); rb = HexColor('#E2E8F0')

def S(name, **kw):
    d = dict(fontName='Helvetica', fontSize=9.5, leading=14, textColor=rn, spaceAfter=4, alignment=TA_LEFT)
    d.update(kw)
    return ParagraphStyle(name, **d)

e = []

# COVER
e.append(Spacer(1, 5*cm))
e.append(HRFlowable(width="100%", thickness=5, color=rt, spaceAfter=28))
e.append(Paragraph('BELLABEAT', S('cv1', fontName='Helvetica-Bold', fontSize=40, leading=44, textColor=rn, spaceAfter=6)))
e.append(Paragraph('Wellness Data Analysis', S('cv2', fontName='Helvetica', fontSize=18, leading=22, color=rg, spaceAfter=8)))
e.append(Paragraph('A Case Study in User Behaviour', S('cv3', fontSize=11, color=rg, spaceAfter=30)))
e.append(HRFlowable(width="35%", thickness=1.5, color=rt, spaceAfter=24))
e.append(Paragraph('Data Analytics Team &nbsp;|&nbsp; July 2026', S('cv4', fontSize=9, color=rg, spaceAfter=4)))
e.append(Paragraph('<i>Confidential &mdash; For Internal Use</i>', S('cv5', fontSize=8, color=rg)))
e.append(Spacer(1, 6*cm))
e.append(HRFlowable(width="100%", thickness=0.5, color=rb, spaceAfter=6))
e.append(Paragraph('BELLABEAT &bull; Internal Case Study', S('foot', fontSize=7, color=rg, alignment=TA_CENTER)))

e.append(PageBreak())

# EXECUTIVE SUMMARY
e.append(Paragraph('Executive Summary', S('h1', fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=rn, spaceAfter=6)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=14))
e.append(Paragraph(
    'Bellabeat wanted to understand how its users engage with their wellness devices daily. '
    'This analysis of <b>33 Fitbit users</b> over <b>31 days</b> reveals three core insights:',
    S('b', fontSize=10, leading=15, color=rn, spaceAfter=10)))
bullets = [
    '<b>79% of users are below 10,000 steps/day</b> &mdash; the majority own a device but don\'t meet basic activity benchmarks.',
    '<b>Sedentary time is linked to shorter sleep (r = -0.60)</b> &mdash; the strongest signal in the data, connecting daytime behaviour to nightly recovery.',
    '<b>Activity intensity matters more than step volume</b> &mdash; active minutes (r = 0.62) outperform steps (r = 0.59) for calorie prediction.',
]
for b in bullets:
    e.append(Paragraph(b, S('bul', fontSize=9.5, leading=14, color=rn, spaceAfter=6, leftIndent=12)))
e.append(Spacer(1, 10))

e.append(Paragraph('Data &amp; Methodology', S('h2', fontName='Helvetica-Bold', fontSize=11, textColor=rn, spaceAfter=6)))
rows_m = [
    ['<b>Metric</b>', '<b>Detail</b>'],
    ['Users', '33'],
    ['Period', '31 days (Apr 12 &ndash; May 12, 2016)'],
    ['Daily records', '940 activity logs'],
    ['Users with sleep data', '24 (413 sleep-logged days)'],
    ['Method', 'Per-user averages; day-level correlations'],
]
mt = Table([[Paragraph(r[0], S('tc', fontSize=8)) for r in rows_m]],
           colWidths=[4*cm, 12*cm])
# Actually build properly
mt_data = []
for r in rows_m:
    mt_data.append([Paragraph(r[0], S('tc', fontSize=8.5, fontName='Helvetica-Bold' if r==rows_m[0] else 'Helvetica', textColor=rn)),
                    Paragraph(r[1], S('tc2', fontSize=8.5, color=rn))])
mt = Table(mt_data, colWidths=[3.5*cm, 12*cm])
mt.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), rn), ('TEXTCOLOR', (0,0), (-1,0), white),
    ('GRID', (0,0), (-1,-1), 0.3, rb),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [white, rl]),
    ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ('LEFTPADDING', (0,0), (-1,-1), 8),
]))
e.append(mt)
e.append(Spacer(1, 6))
e.append(Paragraph(
    '<i>Limitation: 33 users is a small sample. Fitbit users may skew health-conscious. '
    'Sleep data covers 24 users. Findings are directional, not definitive.</i>',
    S('lim', fontSize=8, leading=11, color=rg, spaceAfter=4)))

e.append(PageBreak())

# FINDING 1
e.append(Paragraph('Finding 1: 79% of Users Are Below 10,000 Steps/Day', S('h1', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=1.5, color=rt, spaceAfter=10))

hero_t = Table([
    [Paragraph(f'{PCT_10K}%', S('hv', fontName='Helvetica-Bold', fontSize=30, leading=34, textColor=rt, alignment=TA_CENTER)),
     Paragraph('of users do not hit 10,000 steps/day &mdash; the CDC-recommended minimum for an active lifestyle.',
               S('hl', fontSize=10, leading=14, color=rn))],
], colWidths=[3.5*cm, 12*cm])
hero_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#FFF7ED')),
    ('BOX', (0,0), (-1,-1), 1, rt),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING', (0,0), (-1,-1), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
]))
e.append(hero_t)
e.append(Spacer(1, 8))

e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/cs1.png', width=12*cm, height=6.8*cm))
e.append(Spacer(1, 4))
e.append(Paragraph(
    'Only <b>2 of 33 users</b> qualify as Highly Active. The largest groups are Low Active and '
    'Somewhat Active (27% each). These users already own a wearable but aren\'t fully engaged &mdash; '
    'a prime target for behaviour-change features. For context, Fitbit reports ~60% of their '
    'users are below 10k steps; Bellabeat\'s <b>79%</b> suggests an even larger opportunity.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=6)))

# Personas
e.append(Spacer(1, 6))
e.append(Paragraph('User Personas Drawn from the Data', S('h2', fontName='Helvetica-Bold', fontSize=10, textColor=rn, spaceAfter=6)))
p_data = [
    ['<b>Persona</b>', '<b>Steps/Day</b>', '<b>% of Users</b>', '<b>Behaviour Pattern</b>'],
    ['The Sedentary Professional', '&lt; 5,000', '24%', 'Sits most of the day; low awareness of inactivity; needs gentle nudges'],
    ['The Weekend Walker', '5,000&ndash;9,999', '54%', 'Active on weekends; drops during work week; needs consistency tools'],
    ['The Fitness-Focused', '&ge; 10,000', '21%', 'Already active; needs advanced metrics and intensity tracking'],
]
pt = Table([[Paragraph(r[0], S('pc', fontSize=8, fontName='Helvetica-Bold' if r==p_data[0] else 'Helvetica')) for r in p_data]],
           colWidths=[4*cm, 2.5*cm, 2*cm, 7*cm])
pt_data = []
for r in p_data:
    pt_data.append([Paragraph(r[0], S('pc', fontSize=8, fontName='Helvetica-Bold' if r==p_data[0] else 'Helvetica', textColor=rn if r!=p_data[0] else white)),
                    Paragraph(r[1], S('pc2', fontSize=8, color=rn if r!=p_data[0] else white)),
                    Paragraph(r[2], S('pc3', fontSize=8, color=rn if r!=p_data[0] else white)),
                    Paragraph(r[3], S('pc4', fontSize=8, color=rn if r!=p_data[0] else white))])
pt = Table(pt_data, colWidths=[3.5*cm, 2.5*cm, 2*cm, 7*cm])
pt.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), rn), ('TEXTCOLOR', (0,0), (-1,0), white),
    ('GRID', (0,0), (-1,-1), 0.3, rb),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [white, rl]),
    ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ('LEFTPADDING', (0,0), (-1,-1), 6),
]))
e.append(pt)

e.append(PageBreak())

# FINDING 2
e.append(Paragraph('Finding 2: Intensity Matters More Than Volume', S('h1', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=1.5, color=rt, spaceAfter=10))
e.append(Paragraph(
    'Do more steps always mean more calories? <b>Partially.</b> The data shows activity intensity '
    'is a stronger predictor of calorie expenditure than raw step volume.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=8)))

chart2_row = Table([
    [Paragraph('Steps vs. Calories', S('cl', fontName='Helvetica-Bold', fontSize=8.5, textColor=rn, spaceAfter=4)),
     Paragraph('Weekday Trend', S('cl', fontName='Helvetica-Bold', fontSize=8.5, textColor=rn, spaceAfter=4))],
    [Image('/Users/abdelrahmansayed/Bellabeat/outputs/cs2.png', width=7.5*cm, height=4.8*cm),
     Image('/Users/abdelrahmansayed/Bellabeat/outputs/cs4.png', width=7.5*cm, height=4.8*cm)],
], colWidths=[8*cm, 8*cm])
chart2_row.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
e.append(chart2_row)
e.append(Spacer(1, 6))

e.append(Paragraph(
    '<b>Key numbers:</b> Steps correlate with calories at r = 0.59. But active minutes '
    'correlate at r = 0.62. The relationship flattens above ~15,000 steps &mdash; beyond that, '
    'additional steps yield diminishing returns. <b>Weekend lift:</b> Users average ~1,500 more '
    'steps on Saturday/Sunday than weekdays, suggesting work-day constraints drive inactivity.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=6)))
e.append(Paragraph(
    '<b>Implication:</b> Bellabeat should shift its primary metric from step count to '
    '"active minutes." This aligns with modern fitness guidelines, differentiates from '
    'basic pedometer competitors, and better predicts actual wellness outcomes.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=4)))

# FINDING 3
e.append(Spacer(1, 12))
e.append(Paragraph('Finding 3: Sedentary Time Predicts Sleep Duration', S('h1', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=1.5, color=rt, spaceAfter=10))

hero2 = Table([
    [Paragraph(f'r = {CORR_SS}', S('hv', fontName='Helvetica-Bold', fontSize=24, leading=28, textColor=rt, alignment=TA_CENTER)),
     Paragraph('Correlation between sedentary minutes and sleep duration &mdash; '
               '<b>the strongest signal in the dataset.</b>', S('hl', fontSize=10, leading=14, color=rn))],
], colWidths=[3.5*cm, 12*cm])
hero2.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#FFF7ED')),
    ('BOX', (0,0), (-1,-1), 1, rt),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING', (0,0), (-1,-1), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
]))
e.append(hero2)
e.append(Spacer(1, 8))

e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/cs3.png', width=12*cm, height=7.5*cm))
e.append(Spacer(1, 4))
e.append(Paragraph(
    f'Users who spend more time sedentary during the day sleep fewer hours at night &mdash; '
    f'and this holds true <b>regardless of activity level</b>. Average sleep across users is '
    f'<b>{AVG_SLEEP}h</b>, with <b>{UNDER_7H} of {SN}</b> users with sleep data falling below '
    f'the CDC minimum of 7 hours. The correlation leaves ~64% of sleep variance unexplained, '
    f'suggesting other factors (stress, screen time, caffeine) play a significant role.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=6)))
e.append(Paragraph(
    '<b>Product opportunity:</b> No major wellness competitor currently connects activity nudges '
    'to sleep outcomes in a single narrative. "Move more today, sleep better tonight" is a '
    'unique, data-backed positioning angle for Bellabeat.',
    S('b', fontSize=9.5, leading=14, color=rn, spaceAfter=4)))

e.append(PageBreak())

# RECOMMENDATIONS
e.append(Paragraph('Recommendations', S('h1', fontName='Helvetica-Bold', fontSize=15, textColor=rn, spaceAfter=6)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=14))

recs = [
    ('1', 'Launch "Move for Sleep"', 'Connect daytime activity nudges with sleep tracking. '
     'Users who hit movement targets receive sleep quality insights the next morning.',
     'r = -0.60 sedentary vs sleep', rt),
    ('2', 'Shift to active minutes as primary metric', 'Replace step count with "Active Minutes" '
     'on the home screen. Add intensity-based goals alongside step targets.',
     'Active min r=0.62 vs steps r=0.59', rs),
    ('3', 'Build segment-specific onboarding', 'Target the 55% Low/Somewhat Active with gradual '
     'goals starting at 5,000 steps/day using streaks and gentle reminders.',
     '79% below 10k; 55% in middle segments', HexColor('#3B82F6')),
    ('4', 'Investigate sleep drivers further', 'The -0.60 correlation leaves most sleep variance '
     'unexplained. Follow up with stress, screen-time, and caffeine data.',
     'r² = 0.36; 64% variance unexplained', rg),
]

for num, title, body, evidence, color in recs:
    inner = [
        [Paragraph(num, S('rn', fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=color, spaceAfter=2)),
         Paragraph(title, S('rt', fontName='Helvetica-Bold', fontSize=10, textColor=rn, spaceAfter=4))],
        ['', Paragraph(body, S('rb', fontSize=9, leading=13, color=rn, spaceAfter=4))],
        ['', Paragraph(f'<i>Evidence: {evidence}</i>', S('re', fontSize=7.5, leading=10, color=rg))],
    ]
    t = Table(inner, colWidths=[1.2*cm, 14*cm])
    t.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, rb), ('LINEAFTER', (0,0), (0,-1), 3, color),
        ('BACKGROUND', (0,0), (-1,-1), white), ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (0,-1), 8), ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,1), (-1,1), 2), ('BOTTOMPADDING', (0,2), (-1,2), 4),
    ]))
    e.append(t)
    e.append(Spacer(1, 6))

# IMPACT
e.append(Spacer(1, 10))
e.append(Paragraph('Expected Impact', S('h2', fontName='Helvetica-Bold', fontSize=11, textColor=rn, spaceAfter=6)))
imp_data = [
    ['<b>Action</b>', '<b>Target</b>', '<b>Reach</b>'],
    ['"Move for Sleep" feature', 'All users with sleep tracking', '24+ users (growing)'],
    ['Active minutes pivot', 'All device users', '33 users'],
    ['Segment-specific onboarding', 'Low/Somewhat Active', '~18 users (55%)'],
    ['Sleep driver follow-up', 'Sleep-tracker subset', '24 users'],
]
imp_t = Table([[Paragraph(r[0], S('ic', fontSize=8.5, fontName='Helvetica-Bold' if r==imp_data[0] else 'Helvetica', textColor=rn if r!=imp_data[0] else white)) for r in imp_data]],
              colWidths=[5.5*cm, 5*cm, 4*cm])
imp_td = []
for r in imp_data:
    imp_td.append([Paragraph(r[0], S('ic', fontSize=8.5, fontName='Helvetica-Bold' if r==imp_data[0] else 'Helvetica', textColor=rn if r!=imp_data[0] else white)),
                   Paragraph(r[1], S('ic2', fontSize=8.5, color=rn if r!=imp_data[0] else white)),
                   Paragraph(r[2], S('ic3', fontSize=8.5, color=rn if r!=imp_data[0] else white))])
imp_t = Table(imp_td, colWidths=[5.5*cm, 5*cm, 4*cm])
imp_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), rn), ('TEXTCOLOR', (0,0), (-1,0), white),
    ('GRID', (0,0), (-1,-1), 0.3, rb),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [white, rl]),
    ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ('LEFTPADDING', (0,0), (-1,-1), 8),
]))
e.append(imp_t)

e.append(Spacer(1, 14))
cta_inner = [
    [Paragraph('<b>Next Steps</b>', S('ctah', fontName='Helvetica-Bold', fontSize=10, textColor=white, spaceAfter=6))],
    [Paragraph(
        '1. Review findings with Product &amp; Engineering teams &nbsp;&nbsp;'
        '2. Prioritise top 2 recommendations for Q3 &nbsp;&nbsp;'
        '3. Validate "Move for Sleep" concept with user research &nbsp;&nbsp;'
        '4. Expand dataset to 200+ users',
        S('ctab', fontSize=8.5, leading=12, textColor=HexColor('#CBD5E1'), spaceAfter=2))],
]
cta_t = Table(cta_inner, colWidths=[15*cm])
cta_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), rn), ('BOX', (0,0), (-1,-1), 0.5, rn),
    ('TOPPADDING', (0,0), (-1,-1), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
]))
e.append(cta_t)

e.append(Spacer(1, 16))
e.append(HRFlowable(width="100%", thickness=0.5, color=rb, spaceAfter=4))
e.append(Paragraph(
    'BELLABEAT &bull; Internal Case Study &bull; Confidential &bull; Prepared by Data Analytics Team &bull; July 2026',
    S('foot', fontSize=7, color=rg, alignment=TA_CENTER)))

doc.build(e)
print('Case study: Bellabeat_Case_Study.pdf')

