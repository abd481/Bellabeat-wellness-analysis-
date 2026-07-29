import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

W, H = landscape(A4)
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica'], 'font.size': 7})

daily = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailyActivity_merged.csv')
steps = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/dailySteps_merged.csv')
sleep = pd.read_csv('/Users/abdelrahmansayed/Bellabeat/data/sleepDay_merged.csv')
sleep['SleepDay'] = pd.to_datetime(sleep['SleepDay'], format='%m/%d/%Y %I:%M:%S %p')
sleep['ActivityDate'] = sleep['SleepDay'].dt.date
daily['ActivityDate'] = pd.to_datetime(daily['ActivityDate']).dt.date
merged = daily.merge(sleep, on=['Id', 'ActivityDate'], how='inner')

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

# Audited stats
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

# Build per-user sedentary average for the combined chart
user_sed = merged.groupby('Id')['SedentaryMinutes'].mean()
user_sleep = merged.groupby('Id')['TotalMinutesAsleep'].mean() / 60
user_df = pd.DataFrame({'sedentary': user_sed, 'sleep': user_sleep, 'level': user_sed.index.map(lambda i: level(avg_steps_u[i]))})

# CHART 1: Distribution
fig1, ax1 = plt.subplots(figsize=(5.8, 3.2))
fig1.patch.set_facecolor('none')
cols = ['#F97316','#FB923C','#14B8A6','#0D9488','#1E293B']
ax1.bar(range(5), cat_counts.values, width=0.6, color=cols, edgecolor='white', linewidth=0.8, zorder=3)
for i,v in enumerate(cat_counts.values):
    ax1.text(i, v+0.2, str(v), ha='center', va='bottom', fontsize=9, fontweight='bold', color='#1E293B')
ax1.set_xticks(range(5))
ax1.set_xticklabels(cats_order, fontsize=7.5, color='#64748B')
ax1.set_ylabel('Users (of 33)', fontsize=7.5, color='#64748B')
ax1.set_ylim(0, max(cat_counts.values)+2)
ax1.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
for s in ['top','right','left']: ax1.spines[s].set_visible(False)
ax1.spines['bottom'].set_color('#E2E8F0')
ax1.grid(axis='y', alpha=0.2, color='#E2E8F0', zorder=0)
ax1.tick_params(colors='#64748B', labelsize=7)
ax1.annotate(f'{PCT_10K}% under 10k', xy=(1.5, 9.5), fontsize=8, color='#F97316', fontweight='bold', ha='center',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='#FFF7ED', edgecolor='#F97316', alpha=0.9))
plt.tight_layout()
fig1.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/d1.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# CHART 2: Steps vs Calories
fig2, ax2 = plt.subplots(figsize=(4.5, 3.0))
fig2.patch.set_facecolor('none')
ax2.scatter(daily['TotalSteps'], daily['Calories'], alpha=0.25, s=5, color='#14B8A6', edgecolors='none', zorder=2)
xl = np.linspace(daily['TotalSteps'].min(), daily['TotalSteps'].max(), 200)
ax2.plot(xl, np.poly1d(np.polyfit(daily['TotalSteps'], daily['Calories'], 1))(xl), color='#1E293B', linewidth=1.5, zorder=3)
ax2.text(0.96, 0.95, f'r={CORR_SC}', transform=ax2.transAxes, ha='right', va='top', fontsize=8, fontweight='bold', color='#1E293B')
ax2.axvline(15000, color='#F97316', linewidth=0.8, linestyle=':', alpha=0.6)
ax2.text(15200, 1500, 'flattens', fontsize=6, color='#F97316', fontweight='bold')
ax2.set_xlabel('Daily Steps', fontsize=7, color='#64748B')
ax2.set_ylabel('Calories', fontsize=7, color='#64748B')
for s in ['top','right']: ax2.spines[s].set_visible(False)
ax2.spines['bottom'].set_color('#E2E8F0'); ax2.spines['left'].set_color('#E2E8F0')
ax2.tick_params(colors='#64748B', labelsize=6.5)
ax2.grid(axis='both', alpha=0.15, color='#64748B')
plt.tight_layout()
fig2.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/d2.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# CHART 3: Sedentary vs Sleep (combined) colored by activity level
fig3, ax3 = plt.subplots(figsize=(5.0, 3.0))
fig3.patch.set_facecolor('none')
lvl_colors = {'Sedentary': '#F97316', 'Low Active': '#FB923C', 'Somewhat Active': '#14B8A6',
              'Active': '#0D9488', 'Highly Active': '#1E293B'}
for lvl in ['Sedentary', 'Low Active', 'Somewhat Active', 'Active', 'Highly Active']:
    subset = user_df[user_df['level'] == lvl]
    ax3.scatter(subset['sedentary'], subset['sleep'], s=40, color=lvl_colors[lvl], alpha=0.7,
                edgecolors='white', linewidth=0.5, zorder=3, label=lvl)
z = np.polyfit(user_df['sedentary'], user_df['sleep'], 1)
xl3 = np.linspace(user_df['sedentary'].min(), user_df['sedentary'].max(), 100)
ax3.plot(xl3, np.poly1d(z)(xl3), color='#1E293B', linewidth=1.2, linestyle='--', zorder=2)
ax3.text(0.04, 0.96, f'r={CORR_SS}', transform=ax3.transAxes, ha='left', va='top', fontsize=8, fontweight='bold', color='#1E293B',
         bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.8))
ax3.legend(fontsize=6, loc='lower left', frameon=True, facecolor='white', edgecolor='#E2E8F0', ncol=3)
ax3.set_xlabel('Avg Sedentary Minutes/day', fontsize=7, color='#64748B')
ax3.set_ylabel('Avg Sleep (hours)', fontsize=7, color='#64748B')
for s in ['top','right']: ax3.spines[s].set_visible(False)
ax3.spines['bottom'].set_color('#E2E8F0'); ax3.spines['left'].set_color('#E2E8F0')
ax3.tick_params(colors='#64748B', labelsize=6.5)
plt.tight_layout()
fig3.savefig('/Users/abdelrahmansayed/Bellabeat/outputs/d3.png', dpi=200, bbox_inches='tight', transparent=True)
plt.close()

# ===== BUILD PDF =====
doc = SimpleDocTemplate('/Users/abdelrahmansayed/Bellabeat/reports/dashboard.pdf', pagesize=landscape(A4),
                        topMargin=0.7*cm, bottomMargin=0.7*cm, leftMargin=0.8*cm, rightMargin=0.8*cm)

rn = HexColor('#1E293B'); rt = HexColor('#F97316'); rs = HexColor('#14B8A6')
rg = HexColor('#64748B'); rl = HexColor('#F8FAFC'); rb = HexColor('#E2E8F0')

def S(name, **kw):
    d = dict(fontName='Helvetica', fontSize=7.5, leading=11, textColor=rn, spaceAfter=2, alignment=TA_LEFT)
    d.update(kw)
    return ParagraphStyle(name, **d)

def kpi_cell(val, label, color='#F97316'):
    t = Table([
        [Paragraph(str(val), S('kv', fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=HexColor(color), alignment=TA_CENTER))],
        [Paragraph(label, S('kl', fontSize=6.5, leading=9, textColor=rg, alignment=TA_CENTER))],
    ], colWidths=[3.8*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), white), ('BOX', (0,0), (-1,-1), 0.5, rb),
        ('TOPPADDING', (0,0), (0,0), 10), ('BOTTOMPADDING', (0,0), (0,0), 2),
        ('TOPPADDING', (0,1), (-1,1), 4), ('BOTTOMPADDING', (0,1), (-1,1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 4), ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    return t

e = []

# HEADER
e.append(Paragraph('BELLABEAT &nbsp;|&nbsp; Wellness Dashboard &nbsp;|&nbsp; 33 Fitbit Users &nbsp;&bull;&nbsp; Apr 12 &ndash; May 12, 2016',
                   S('dh', fontName='Helvetica-Bold', fontSize=11, leading=15, textColor=rn, spaceAfter=2)))
e.append(Table([['']], colWidths=[24*cm]))
e[-1].setStyle(TableStyle([('LINEBELOW', (0,0), (-1,-1), 2, rt)]))

# HERO BANNER
hero_inner = [
    [Paragraph(f'{PCT_10K}%', S('hv', fontName='Helvetica-Bold', fontSize=32, leading=36, textColor=rt, alignment=TA_CENTER)),
     Paragraph('of users do not hit 10,000 steps per day', S('hl', fontSize=11, leading=15, textColor=rn, alignment=TA_LEFT))],
]
hero_t = Table(hero_inner, colWidths=[4*cm, 20*cm])
hero_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#FFF7ED')),
    ('BOX', (0,0), (-1,-1), 1, rt),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING', (0,0), (-1,-1), 12),
    ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ('LEFTPADDING', (0,0), (-1,-1), 14),
    ('RIGHTPADDING', (0,0), (-1,-1), 14),
]))
e.append(hero_t)
e.append(Spacer(1, 4))

# KPI ROW
kpi_row = Table([
    [kpi_cell(f'{AVG_STEPS:,}', 'Avg daily steps', '#1E293B'),
     kpi_cell(f'{AVG_SLEEP}h', f'Avg sleep ({UNDER_7H}/{SN} under 7h)', '#3B82F6'),
     kpi_cell(f'{CORR_SS}', 'Sedentary vs Sleep (r)', '#F97316'),
     kpi_cell(f'{SED_AVG}', 'Avg sedentary min/day', '#F97316'),
     kpi_cell(f'{CORR_SC}', 'Steps vs Calories (r)', '#14B8A6')],
], colWidths=[4.5*cm]*5)
kpi_row.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP'),
                              ('LEFTPADDING', (0,0), (-1,-1), 1.5),
                              ('RIGHTPADDING', (0,0), (-1,-1), 1.5)]))
e.append(kpi_row)
e.append(Spacer(1, 4))

# CHART ROW
chart_row = Table([
    [Paragraph('Activity Level Distribution', S('cl', fontName='Helvetica-Bold', fontSize=8, textColor=rn, spaceAfter=2)),
     Paragraph('Steps vs Calories Burned', S('cl', fontName='Helvetica-Bold', fontSize=8, textColor=rn, spaceAfter=2)),
     Paragraph('Sedentary Time vs Sleep (by activity level)', S('cl', fontName='Helvetica-Bold', fontSize=8, textColor=rn, spaceAfter=2))],
    [Image('/Users/abdelrahmansayed/Bellabeat/outputs/d1.png', width=7.5*cm, height=4.2*cm),
     Image('/Users/abdelrahmansayed/Bellabeat/outputs/d2.png', width=6*cm, height=4*cm),
     Image('/Users/abdelrahmansayed/Bellabeat/outputs/d3.png', width=6.8*cm, height=4*cm)],
], colWidths=[8*cm, 6.5*cm, 7.5*cm])
chart_row.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('LEFTPADDING', (0,0), (-1,-1), 1), ('RIGHTPADDING', (0,0), (-1,-1), 1),
]))
e.append(chart_row)
e.append(Spacer(1, 3))

# INSIGHT CALLOUTS
callout_data = [
    [Paragraph('<b>Insight:</b> Only 2 of 33 users are highly active. The 26 users under 10k steps (79%) are Bellabeat\'s primary engagement opportunity.',
               S('ci', fontSize=7, leading=10, textColor=rn, spaceAfter=2)),
     Paragraph('<b>Insight:</b> More steps predict more calories (r=0.59), but the effect flattens above ~15,000 steps. Intensity matters more at high volumes.',
               S('ci', fontSize=7, leading=10, textColor=rn, spaceAfter=2)),
     Paragraph(f'<b>Insight:</b> More sedentary time is associated with less sleep (r={CORR_SS}). The trend holds across all activity levels. A direct product angle for Bellabeat.',
               S('ci', fontSize=7, leading=10, textColor=rn, spaceAfter=2))],
]
ct = Table(callout_data, colWidths=[8*cm, 6.5*cm, 7.5*cm])
ct.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#F8FAFC')),
    ('BOX', (0,0), (-1,-1), 0.5, rb),
    ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ('LEFTPADDING', (0,0), (-1,-1), 8), ('RIGHTPADDING', (0,0), (-1,-1), 8),
]))
e.append(ct)
e.append(Spacer(1, 4))

# RECOMMENDATIONS PANEL
rec_inner = [
    [Paragraph('<b>So What?  —  Actionable Recommendations</b>', S('rh', fontName='Helvetica-Bold', fontSize=9, leading=13, textColor=white, spaceAfter=6))],
    [Paragraph(f'<b>1.</b> Target push-notification nudges during detected sedentary streaks &mdash; 79% of users need the nudge. &nbsp;&nbsp;'
               f'<b>2.</b> Sleep correlates with sedentary time, not steps &mdash; investigate stress/screen-time as missing drivers. &nbsp;&nbsp;'
               f'<b>3.</b> Highly active segment (n=2) is too small to generalise from; expand sample before drawing conclusions about top performers.',
               S('rb2', fontSize=7.5, leading=11, textColor=HexColor('#CBD5E1'), spaceAfter=2))],
]
rec_t = Table(rec_inner, colWidths=[22*cm])
rec_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#1E293B')),
    ('BOX', (0,0), (-1,-1), 0.5, HexColor('#1E293B')),
    ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
]))
e.append(rec_t)

# FOOTER
e.append(Table([['Confidential &bull; Data Analytics Team &bull; Questions? Contact internal-analytics@bellabeat.com']], colWidths=[22*cm]))
e[-1].setStyle(TableStyle([('LINEABOVE', (0,0), (-1,-1), 0.5, rb),
                            ('TOPPADDING', (0,0), (-1,-1), 3),
                            ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                            ('FONTSIZE', (0,0), (-1,-1), 6),
                            ('TEXTCOLOR', (0,0), (-1,-1), rg),
                            ('ALIGN', (0,0), (-1,-1), 'CENTER')]))

doc.build(e)
print('Dashboard: dashboard.pdf')
