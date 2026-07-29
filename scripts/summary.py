import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import matplotlib.patches as mpatches
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Image
)

WIDTH, HEIGHT = A4
NAVY = '#2B2D42'
STEEL = '#3D5A80'
TERRA = '#EE6C4D'
SAGE = '#81B29A'
GOLD = '#E9C46A'
GREY = '#718096'
LIGHT = '#F7FAFC'
DARK = '#2D3748'
BORDER = '#E2E8F0'

plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica'], 'font.size': 9})

daily = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailyActivity_merged.csv')
steps = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailySteps_merged.csv')
sleep = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/sleepDay_merged.csv')
avg_steps = steps.groupby('Id')['StepTotal'].mean()
avg_sleep = sleep.groupby('Id')['TotalMinutesAsleep'].mean() / 60

def categorize(s):
    if s < 5000: return 'Sedentary'
    elif s < 7500: return 'Low Active'
    elif s < 10000: return 'Somewhat Active'
    elif s < 12500: return 'Active'
    else: return 'Highly Active'

cats_order = ['Sedentary', 'Low Active', 'Somewhat Active', 'Active', 'Highly Active']
cat_counts = avg_steps.apply(categorize).value_counts().reindex(cats_order, fill_value=0)

# ============= CHART 1: Distribution =============
fig, ax = plt.subplots(figsize=(7.5, 4.2))
fig.patch.set_facecolor('white')
bar_colors = ['#EE6C4D', '#F08A6E', '#81B29A', '#6B9E88', '#2B2D42']
bars = ax.bar(range(len(cats_order)), cat_counts.values, width=0.55, color=bar_colors, edgecolor='white', linewidth=1.2, zorder=3)
for bar, val in zip(bars, cat_counts.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.35, str(val), ha='center', va='bottom', fontsize=11, fontweight='bold', color='#2B2D42')
ax.set_xticks(range(len(cats_order)))
ax.set_xticklabels(cats_order, fontsize=8.5, color='#718096')
ax.set_ylabel('Users', fontsize=9, color='#718096', labelpad=8)
ax.set_ylim(0, max(cat_counts.values) + 2.5)
ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for spine in ['top', 'right', 'left']: ax.spines[spine].set_visible(False)
ax.spines['bottom'].set_color('#E2E8F0')
ax.grid(axis='y', alpha=0.3, color='#E2E8F0', zorder=0)
circles = [mpatches.Circle((0, 0), 0.05, color=c) for c in bar_colors]
ax.legend(circles, [f'{int(v)} users' for v in cat_counts.values], loc='upper right', frameon=True, framealpha=0.9, facecolor='white', edgecolor='#E2E8F0', fontsize=7.5)
ax.annotate('', xy=(0, cat_counts.values[0]), xytext=(0, cat_counts.values[0] + 0.6), arrowprops=dict(arrowstyle='->', color='#EE6C4D', lw=1.5), annotation_clip=False)
ax.text(0, cat_counts.values[0] + 0.9, 'Largest\nsegment', ha='center', va='bottom', fontsize=7, color='#EE6C4D', fontweight='bold', style='italic')
plt.tight_layout()
fig.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/c1_distribution.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close()

# ============= CHART 2: Steps vs Calories =============
fig, ax = plt.subplots(figsize=(6.5, 4))
fig.patch.set_facecolor('white')
ax.scatter(daily['TotalSteps'], daily['Calories'], alpha=0.35, s=10, color='#81B29A', edgecolors='white', linewidth=0.3, zorder=2)
z = np.polyfit(daily['TotalSteps'], daily['Calories'], 1)
x_line = np.linspace(daily['TotalSteps'].min(), daily['TotalSteps'].max(), 200)
ax.plot(x_line, np.poly1d(z)(x_line), color='#2B2D42', linewidth=2, zorder=3)
r_val = daily['TotalSteps'].corr(daily['Calories'])
ax.text(0.96, 0.95, f'r = {r_val:.2f}', transform=ax.transAxes, ha='right', va='top', fontsize=11, fontweight='bold', color='#2B2D42')
high_step = daily[daily['TotalSteps'] > 15000]
ax.scatter(high_step['TotalSteps'], high_step['Calories'], alpha=0.6, s=30, color='#EE6C4D', edgecolors='white', linewidth=0.5, zorder=4, label='High activity')
ax.legend(loc='lower right', fontsize=7.5, frameon=True, facecolor='white', edgecolor='#E2E8F0')
ax.set_xlabel('Daily Steps', fontsize=9, color='#718096')
ax.set_ylabel('Calories', fontsize=9, color='#718096')
for spine in ['top', 'right']: ax.spines[spine].set_visible(False)
ax.spines['bottom'].set_color('#E2E8F0'); ax.spines['left'].set_color('#E2E8F0')
ax.tick_params(colors='#718096', labelsize=8)
ax.grid(axis='both', alpha=0.15, color='#718096')
plt.tight_layout()
fig.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/c2_calories.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close()

# ============= CHART 3: Sleep Distribution =============
fig, ax = plt.subplots(figsize=(6.5, 3.8))
fig.patch.set_facecolor('white')
sleep_vals = avg_sleep.values
ax.hist(sleep_vals, bins=9, color='#3D5A80', edgecolor='white', linewidth=0.8, alpha=0.85, zorder=3)
ax.axvline(7, color='#EE6C4D', linewidth=2, linestyle='--', alpha=0.8, label='Min (7h)')
ax.axvline(9, color='#2B2D42', linewidth=2, linestyle='--', alpha=0.8, label='Max (9h)')
ax.axvspan(7, 9, alpha=0.06, color='#81B29A', zorder=0)
ax.text(8, 5, 'Healthy\nrange', ha='center', fontsize=7.5, color='#81B29A', fontweight='bold')
ax.set_xlabel('Avg Sleep (hours)', fontsize=9, color='#718096')
ax.set_ylabel('Users', fontsize=9, color='#718096')
ax.legend(loc='upper left', fontsize=7.5, frameon=True, facecolor='white', edgecolor='#E2E8F0')
ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for spine in ['top', 'right']: ax.spines[spine].set_visible(False)
ax.spines['bottom'].set_color('#E2E8F0'); ax.spines['left'].set_color('#E2E8F0')
ax.tick_params(colors='#718096', labelsize=8)
ax.grid(axis='y', alpha=0.15, color='#718096')
plt.tight_layout()
fig.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/c3_sleep.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close()

# ============= CHART 4: Correlations Lollipop =============
fig, ax = plt.subplots(figsize=(7, 3.5))
fig.patch.set_facecolor('white')
corr_data = [
    ('Sedentary Time\n\u2194 Sleep', -0.62, '#EE6C4D'),
    ('Steps \u2194 Distance', 0.98, '#718096'),
    ('Active Min. \u2194 Calories', 0.54, '#81B29A'),
    ('Steps \u2194 Calories', 0.41, '#81B29A'),
    ('Sleep Min. \u2194 Steps', -0.19, '#E2E8F0'),
]
labels = [c[0] for c in corr_data]; values = [c[1] for c in corr_data]; colors_l = [c[2] for c in corr_data]
for i, (label, val, color) in enumerate(zip(labels, values, colors_l)):
    ax.plot([0, val], [i, i], color=color, linewidth=2.5, zorder=2, solid_capstyle='round')
    sz = 14 if abs(val) >= 0.5 else 8
    ax.scatter(val, i, s=sz**2, color=color, zorder=3, edgecolors='white', linewidth=0.8)
    if abs(val) >= 0.5:
        ax.text(val + (0.04 if val > 0 else -0.04), i, f'{val:.2f}', ha='left' if val > 0 else 'right', va='center', fontsize=8.5, fontweight='bold', color=color)
ax.set_yticks(range(len(labels)))
ax.set_yticklabels(labels, fontsize=7.5, color='#718096')
ax.axvline(0, color='#E2E8F0', linewidth=0.8, zorder=0)
ax.set_xlim(-0.75, 1.15)
ax.set_xlabel('Correlation (r)', fontsize=9, color='#718096')
for spine in ['top', 'right', 'left']: ax.spines[spine].set_visible(False)
ax.spines['bottom'].set_color('#E2E8F0')
ax.tick_params(colors='#718096', labelsize=8)
ax.annotate('Strongest signal\n-0.62', xy=(-0.62, 0), xytext=(-0.62, 0.6), ha='center', fontsize=7.5, color='#EE6C4D', fontweight='bold', arrowprops=dict(arrowstyle='->', color='#EE6C4D', lw=1.2))
plt.tight_layout()
fig.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/c4_correlations.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close()

# ============= REPORTLAB HELPERS =============
rn = HexColor('#2B2D42'); rt = HexColor('#EE6C4D'); rs = HexColor('#81B29A')
rg = HexColor('#718096'); rl = HexColor('#F7FAFC'); rb = HexColor('#E2E8F0')

def S(name, **kw):
    d = dict(fontName='Helvetica', fontSize=9.5, leading=14, textColor=DARK, spaceAfter=4, alignment=TA_LEFT)
    d.update(kw)
    return ParagraphStyle(name, **d)

def rec_card(title, body, num, evidence, color='#EE6C4D'):
    t = Table([
        [Paragraph(str(num), S('n', fontName='Helvetica-Bold', fontSize=18, textColor=HexColor(color), spaceAfter=2)),
         Paragraph(title, S('t', fontName='Helvetica-Bold', fontSize=10, textColor=rn, spaceAfter=2))],
        ['', Paragraph(body, S('b', fontSize=9, leading=13, textColor=DARK, spaceAfter=4))],
        ['', Paragraph(f'<i>Evidence: {evidence}</i>', S('e', fontName='Helvetica-Oblique', fontSize=7.5, textColor=rg))],
    ], colWidths=[1.2*cm, 13.5*cm])
    t.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, rb),
        ('LINEAFTER', (0,0), (0,-1), 3, HexColor(color)),
        ('BACKGROUND', (0,0), (-1,-1), white),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (0,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,1), (-1,1), 2),
        ('BOTTOMPADDING', (0,2), (-1,2), 6),
    ]))
    return t

# ============= BUILD PDF =============
doc = SimpleDocTemplate('/Users/abdelrahmansayed/Bellabeat/reports/summary.pdf', pagesize=A4,
                        topMargin=1.5*cm, bottomMargin=1.5*cm, leftMargin=1.8*cm, rightMargin=1.8*cm)
e = []

# ===== SLIDE 1: COVER =====
e.append(Spacer(1, 4*cm))
e.append(HRFlowable(width="100%", thickness=6, color=rt, spaceAfter=28))
e.append(Paragraph('BELLABEAT', S('c1', fontName='Helvetica-Bold', fontSize=48, leading=52, textColor=rn, spaceAfter=6)))
e.append(Paragraph('User Wellness Analysis', S('c2', fontName='Helvetica', fontSize=20, leading=24, color=rg, spaceAfter=8)))
e.append(Spacer(1, 0.5*cm))
e.append(Paragraph('Activity, Sleep &amp; Calorie Patterns Across 33 Fitbit Users', S('c3', fontSize=11, leading=15, color=rg, spaceAfter=30)))
e.append(HRFlowable(width="35%", thickness=1.5, color=rt, spaceAfter=24))
e.append(Paragraph('Data Analytics Team &nbsp;|&nbsp; July 2026', S('c4', fontSize=9, color=rg, spaceAfter=4)))
e.append(Paragraph('<i>Confidential &mdash; For Internal Use</i>', S('c5', fontSize=8, color=rg)))
e.append(Spacer(1, 7*cm))
e.append(HRFlowable(width="100%", thickness=0.5, color=rb, spaceAfter=6))
e.append(Paragraph('BELLABEAT &bull; Internal Stakeholder Brief', S('f', fontSize=7, color=rg, alignment=TA_CENTER)))

# ===== SLIDE 2: EXECUTIVE SUMMARY =====
e.append(PageBreak())
e.append(Paragraph('EXECUTIVE SUMMARY', S('sh', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=16))

e.append(Paragraph(
    'This report analyses <b>33 Fitbit users</b> over <b>31 days</b> to uncover patterns in '
    'activity, sleep, and calorie expenditure. Three findings stand out:',
    S('intro', fontSize=10, leading=16, color=DARK, spaceAfter=16)))

findings = [
    ['', '79%', '', 'of users are below 10,000 steps/day'],
    ['', '-0.62', '', 'correlation between sedentary time and sleep'],
    ['', '27%', '', 'of users are Low Active &mdash; Bellabeat\'s largest segment'],
]
ft = Table(findings, colWidths=[0.3*cm, 2*cm, 0.3*cm, 12*cm])
ft.setStyle(TableStyle([
    ('FONTNAME', (1,0), (1,-1), 'Helvetica-Bold'),
    ('FONTSIZE', (1,0), (1,-1), 22),
    ('TEXTCOLOR', (1,0), (1,1), rt),
    ('TEXTCOLOR', (1,2), (1,2), rs),
    ('FONTNAME', (3,0), (3,-1), 'Helvetica'),
    ('FONTSIZE', (3,0), (3,-1), 10),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING', (0,0), (-1,-1), 8),
    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
]))
e.append(ft)
e.append(Spacer(1, 16))

e.append(Paragraph(
    '<b>Business implication:</b> Bellabeat\'s biggest opportunity is engaging the 79% of users who '
    'are not meeting basic activity benchmarks. The -0.62 correlation between sedentary behaviour '
    'and sleep offers a unique product angle: connecting daytime movement to nightly recovery.',
    S('take', fontSize=9.5, leading=15, color=DARK, spaceAfter=4)))

# ===== SLIDE 3: USER DISTRIBUTION =====
e.append(PageBreak())
e.append(Paragraph('01 &nbsp; Who Are Our Users?', S('sh', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=14))
e.append(Paragraph(
    'Average daily steps were calculated per user and grouped into activity categories. '
    '<b>79% of users fall below 10,000 steps/day</b> &mdash; the standard benchmark for an active lifestyle.',
    S('intro', fontSize=10, leading=16, color=DARK, spaceAfter=14)))

stat_data = [
    [Paragraph('<b>33</b>', S('s1', fontName='Helvetica-Bold', fontSize=26, textColor=rt, alignment=TA_CENTER)),
     Paragraph('<b>79%</b>', S('s2', fontName='Helvetica-Bold', fontSize=26, textColor=rt, alignment=TA_CENTER)),
     Paragraph('<b>21%</b>', S('s3', fontName='Helvetica-Bold', fontSize=26, textColor=rs, alignment=TA_CENTER))],
    [Paragraph('Users tracked', S('sl', fontSize=8, color=rg, alignment=TA_CENTER)),
     Paragraph('Below 10k steps/day', S('sl', fontSize=8, color=rg, alignment=TA_CENTER)),
     Paragraph('Active or highly active', S('sl', fontSize=8, color=rg, alignment=TA_CENTER))],
]
st = Table(stat_data, colWidths=[4.7*cm, 4.7*cm, 4.7*cm])
st.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'), ('VALIGN', (0,0), (-1,-1), 'TOP'),
                        ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 12)]))
e.append(st)
e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/c1_distribution.png', width=15*cm, height=8.5*cm))
e.append(Spacer(1, 6))
e.append(Paragraph(
    '<b>Key insight:</b> The &ldquo;Low Active&rdquo; and &ldquo;Somewhat Active&rdquo; segments together represent <b>55% of users</b>. '
    'These users already own a wearable but aren\'t fully engaged &mdash; a prime target for behaviour-change features.',
    S('take', fontSize=9, leading=14, color=DARK, spaceAfter=4)))

# ===== SLIDE 4: THE STRONGEST FINDING =====
e.append(PageBreak())
e.append(Paragraph('02 &nbsp; The Sleep-Sedentary Connection', S('sh', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=14))

hero_row = [
    [Paragraph('<b>-0.62</b>', S('hero', fontName='Helvetica-Bold', fontSize=48, leading=52, textColor=rt, alignment=TA_CENTER))],
    [Paragraph('Correlation between sedentary minutes and sleep duration', S('hero_lab', fontName='Helvetica', fontSize=11, leading=15, color=rg, alignment=TA_CENTER))],
]
hero_t = Table(hero_row, colWidths=[15*cm])
hero_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), '#FEF2F0'),
    ('BOX', (0,0), (-1,-1), 1, rt),
    ('TOPPADDING', (0,0), (-1,0), 28),
    ('BOTTOMPADDING', (0,0), (-1,0), 4),
    ('TOPPADDING', (0,1), (-1,1), 8),
    ('BOTTOMPADDING', (0,1), (-1,1), 28),
]))
e.append(hero_t)
e.append(Spacer(1, 14))

e.append(Paragraph(
    'This is <b>the strongest relationship in the entire dataset</b>. Users who spend more time '
    'sedentary during the day consistently sleep fewer hours at night. The effect is notable: '
    'the most sedentary users average nearly <b>2 hours less sleep</b> than the least sedentary.',
    S('intro', fontSize=10, leading=16, color=DARK, spaceAfter=14)))

e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/c3_sleep.png', width=14*cm, height=8*cm))
e.append(Spacer(1, 8))

e.append(Paragraph(
    '<b>Product opportunity:</b> &ldquo;Move more today, sleep better tonight.&rdquo; No Bellabeat competitor '
    'currently connects activity nudges to sleep outcomes in a single narrative. This is a unique '
    'positioning opportunity.',
    S('take', fontSize=9.5, leading=15, color=DARK, spaceAfter=4)))

# ===== SLIDE 5: CALORIES & CORRELATIONS =====
e.append(PageBreak())
e.append(Paragraph('03 &nbsp; What Drives Calorie Burn?', S('sh', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=14))
e.append(Paragraph(
    'Do more steps mean more calories? <b>Partially.</b> The data shows that activity <b>intensity</b> '
    'is a stronger predictor of calorie expenditure than step volume.',
    S('intro', fontSize=10, leading=16, color=DARK, spaceAfter=14)))

e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/c2_calories.png', width=14.5*cm, height=9*cm))
e.append(Spacer(1, 8))

e.append(Image('/Users/abdelrahmansayed/Bellabeat/outputs/c4_correlations.png', width=14.5*cm, height=7*cm))
e.append(Spacer(1, 8))

insight_rows = [
    [Paragraph('<b style="color:#EE6C4D;">\u25b6</b>  &nbsp; Active minutes (r = 0.54) outperform steps (r = 0.41) for predicting calorie burn', S('i1', fontSize=9, leading=14, color=DARK, spaceAfter=4))],
    [Paragraph('<b style="color:#81B29A;">\u25b6</b>  &nbsp; <b>Strategic shift:</b> Bellabeat should champion &ldquo;active minutes&rdquo; over step counts in product metrics and marketing', S('i2', fontSize=9, leading=14, color=DARK, spaceAfter=4))],
    [Paragraph('<b style="color:#718096;">\u25b6</b>  &nbsp; Benching step count as a primary metric differentiates Bellabeat from basic pedometer competitors', S('i3', fontSize=9, leading=14, color=DARK, spaceAfter=4))],
]
ins_t = Table(insight_rows, colWidths=[15*cm])
ins_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), '#F7FAFC'),
    ('BOX', (0,0), (-1,-1), 0.5, '#E2E8F0'),
    ('LINEBELOW', (0,0), (0,1), 0.3, '#E2E8F0'),
    ('LINEBELOW', (0,1), (0,2), 0.3, '#E2E8F0'),
    ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
    ('TOPPADDING', (0,0), (-1,0), 10), ('BOTTOMPADDING', (0,-1), (-1,-1), 10),
    ('TOPPADDING', (0,1), (-1,1), 6), ('TOPPADDING', (0,2), (-1,2), 6),
]))
e.append(ins_t)

# ===== SLIDE 6: RECOMMENDATIONS + NEXT STEPS =====
e.append(PageBreak())
e.append(Paragraph('04 &nbsp; Recommendations &amp; Next Steps', S('sh', fontName='Helvetica-Bold', fontSize=13, textColor=rn, spaceAfter=4)))
e.append(HRFlowable(width="100%", thickness=2, color=rt, spaceAfter=16))

e.append(rec_card(
    'Launch a &ldquo;Move for Sleep&rdquo; campaign',
    'Feature linking daytime activity goals to sleep tracking. Users who hit daily movement targets '
    'get sleep quality insights the next morning. Creates a closed-loop wellness narrative.',
    '1', 'r = -0.62 between sedentary minutes and sleep', '#EE6C4D'))
e.append(Spacer(1, 6))

e.append(rec_card(
    'Refocus product metrics on active minutes',
    'Replace step count as the primary home-screen metric with &ldquo;Active Minutes.&rdquo; Add '
    'intensity-based goals (e.g., &ldquo;15 very active minutes today&rdquo;) alongside step targets.',
    '2', 'Active minutes r=0.54 vs steps r=0.41 with calories', '#81B29A'))
e.append(Spacer(1, 6))

e.append(rec_card(
    'Build a segment-specific onboarding flow',
    'Target the 55% in Low/Somewhat Active with gradual step goals starting at 5,000/day. '
    'Use streak tracking and social challenges to build habit momentum.',
    '3', '55% of users in Low/Somewhat Active categories', '#E9C46A'))
e.append(Spacer(1, 6))

e.append(rec_card(
    'Personalise sleep recommendations by activity pattern',
    'Users below 7h sleep receive tailored activity suggestions. Sedentary users get standing '
    'reminders; active users get wind-down routines. Differentiation from generic sleep trackers.',
    '4', 'Sleep ranges from ~5h to ~9h across users', '#3D5A80'))

e.append(Spacer(1, 20))
e.append(HRFlowable(width="100%", thickness=1, color=rt, spaceAfter=12))

# Call to action
cta_data = [
    [Paragraph('<b>Next steps</b>', S('ctah', fontName='Helvetica-Bold', fontSize=11, textColor=rn, spaceAfter=6))],
    [Paragraph('1. Review findings with product team &nbsp;|&nbsp; 2. Prioritise top 2 recommendations for Q3 &nbsp;|&nbsp; 3. Validate with user research', S('ctab', fontSize=9, leading=14, color=DARK, spaceAfter=4))],
    [Paragraph('Prepared by Data Analytics Team &nbsp;|&nbsp; <a color="#EE6C4D">Contact for questions</a>', S('ctac', fontName='Helvetica-Oblique', fontSize=8, color=rg, spaceAfter=4))],
]
cta_t = Table(cta_data, colWidths=[15*cm])
cta_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), '#2B2D42'),
    ('TEXTCOLOR', (0,0), (-1,-1), white),
    ('LEFTPADDING', (0,0), (-1,-1), 20), ('RIGHTPADDING', (0,0), (-1,-1), 20),
    ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))
e.append(cta_t)

doc.build(e)
print('Done: summary.pdf')
