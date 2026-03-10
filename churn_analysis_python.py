import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
import matplotlib.patches as mpatches
import warnings
warnings.filterwarnings('ignore')

# ── Load data ──────────────────────────────────────────────────────────────────
customers = pd.read_csv('/home/claude/saas_churn/data/customers.csv', parse_dates=['signup_date'])
subs      = pd.read_csv('/home/claude/saas_churn/data/subscriptions.csv', parse_dates=['renewal_date'])
usage     = pd.read_csv('/home/claude/saas_churn/data/usage_metrics.csv', parse_dates=['last_activity_date'])

df = customers.merge(subs, on='customer_id').merge(usage, on='customer_id')
df['tenure_months'] = ((pd.Timestamp.now() - df['signup_date']).dt.days / 30).round(0).astype(int)

# ── Palette ────────────────────────────────────────────────────────────────────
PRIMARY    = '#2563EB'
DANGER     = '#DC2626'
SUCCESS    = '#16A34A'
WARNING    = '#D97706'
NEUTRAL    = '#6B7280'
BG         = '#F8FAFC'
CARD_BG    = '#FFFFFF'
PLAN_COLORS = {'Starter':'#93C5FD','Growth':'#3B82F6','Professional':'#1D4ED8','Enterprise':'#1E3A8A'}
REGION_COLORS = {'North America':'#2563EB','Europe':'#7C3AED','APAC':'#059669','LATAM':'#D97706','Middle East':'#DC2626'}

def fmt_currency(x, pos=None): return f'${x:,.0f}'
def style_axis(ax):
    ax.set_facecolor(CARD_BG)
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#E5E7EB')
    ax.tick_params(colors='#374151', labelsize=9)
    ax.yaxis.label.set_color('#374151')
    ax.xaxis.label.set_color('#374151')
    ax.title.set_color('#111827')

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 – EXECUTIVE OVERVIEW  (2×3 grid)
# ══════════════════════════════════════════════════════════════════════════════
fig1 = plt.figure(figsize=(18, 11), facecolor=BG)
fig1.suptitle('SaaS Churn & Revenue Analysis — Executive Overview',
              fontsize=16, fontweight='bold', color='#111827', y=0.98)
gs = GridSpec(2, 3, figure=fig1, hspace=0.45, wspace=0.35)

# KPI Cards row
kpis = [
    (df.shape[0], 'Total Customers', PRIMARY, '👥'),
    (f"{df['churned'].mean()*100:.1f}%", 'Overall Churn Rate', DANGER, '📉'),
    (f"${subs.loc[subs['churned']==0,'monthly_fee'].sum():,.0f}", 'Current MRR', SUCCESS, '💰'),
    (f"${subs.loc[subs['churned']==1,'monthly_fee'].sum():,.0f}", 'Revenue Lost to Churn', DANGER, '⚠️'),
]
for i, (val, label, color, icon) in enumerate(kpis[:3]):
    ax = fig1.add_subplot(gs[0, i])
    ax.set_facecolor(CARD_BG)
    ax.axis('off')
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.add_patch(plt.Rectangle((0,0),1,1, transform=ax.transAxes,
                                color=color, alpha=0.08, zorder=0))
    ax.text(0.5, 0.65, str(val), transform=ax.transAxes,
            ha='center', va='center', fontsize=26, fontweight='bold', color=color)
    ax.text(0.5, 0.25, f'{icon}  {label}', transform=ax.transAxes,
            ha='center', va='center', fontsize=10, color=NEUTRAL)

# Churn by Plan Type (bar)
ax4 = fig1.add_subplot(gs[1, 0])
plan_churn = df.groupby('plan_type').agg(
    churn_rate=('churned','mean'), count=('churned','count')
).reset_index().sort_values('churn_rate', ascending=False)
bars = ax4.bar(plan_churn['plan_type'], plan_churn['churn_rate']*100,
               color=[PLAN_COLORS[p] for p in plan_churn['plan_type']], edgecolor='white', linewidth=0.5)
for bar, val in zip(bars, plan_churn['churn_rate']):
    ax4.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
             f'{val*100:.1f}%', ha='center', va='bottom', fontsize=8, fontweight='bold', color='#374151')
ax4.set_title('Churn Rate by Plan Type', fontweight='bold', fontsize=11)
ax4.set_ylabel('Churn Rate (%)')
ax4.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax4)

# Churn by Contract Type
ax5 = fig1.add_subplot(gs[1, 1])
contract_churn = df.groupby('contract_type')['churned'].mean().reset_index()
colors_c = [SUCCESS if c=='annual' else DANGER for c in contract_churn['contract_type']]
bars2 = ax5.bar(contract_churn['contract_type'].str.title(),
                contract_churn['churned']*100, color=colors_c, edgecolor='white', linewidth=0.5, width=0.5)
for bar, val in zip(bars2, contract_churn['churned']):
    ax5.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
             f'{val*100:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold', color='#374151')
ax5.set_title('Monthly vs Annual Contract Churn', fontweight='bold', fontsize=11)
ax5.set_ylabel('Churn Rate (%)')
ax5.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax5)

# MRR by Plan
ax6 = fig1.add_subplot(gs[1, 2])
active = df[df['churned']==0]
mrr_plan = active.groupby('plan_type')['monthly_fee'].sum().sort_values(ascending=True)
colors_p = [PLAN_COLORS[p] for p in mrr_plan.index]
bars3 = ax6.barh(mrr_plan.index, mrr_plan.values, color=colors_p, edgecolor='white')
for bar, val in zip(bars3, mrr_plan.values):
    ax6.text(val+200, bar.get_y()+bar.get_height()/2,
             f'${val:,.0f}', va='center', fontsize=8, fontweight='bold', color='#374151')
ax6.set_title('MRR by Plan (Active Customers)', fontweight='bold', fontsize=11)
ax6.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_currency))
style_axis(ax6)
fig1.savefig('/home/claude/saas_churn/python/fig1_executive.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close(fig1)

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 – CUSTOMER SEGMENTATION  (2×3)
# ══════════════════════════════════════════════════════════════════════════════
fig2 = plt.figure(figsize=(18, 11), facecolor=BG)
fig2.suptitle('SaaS Churn Analysis — Customer Segmentation Dashboard',
              fontsize=16, fontweight='bold', color='#111827', y=0.98)
gs2 = GridSpec(2, 3, figure=fig2, hspace=0.45, wspace=0.38)

# Churn by Region (horizontal bar)
ax1 = fig2.add_subplot(gs2[0, 0:2])
reg_churn = df.groupby('region').agg(
    churn_rate=('churned','mean'), customers=('churned','count'),
    mrr_lost=('monthly_fee', lambda x: x[df.loc[x.index,'churned']==1].sum())
).reset_index().sort_values('churn_rate', ascending=True)
reg_churn['mrr_lost'] = df[df['churned']==1].groupby('region')['monthly_fee'].sum().reindex(reg_churn['region']).values
bars_r = ax1.barh(reg_churn['region'], reg_churn['churn_rate']*100,
                  color=[REGION_COLORS[r] for r in reg_churn['region']], edgecolor='white')
for bar, val, n in zip(bars_r, reg_churn['churn_rate'], reg_churn['customers']):
    ax1.text(val*100+0.3, bar.get_y()+bar.get_height()/2,
             f'{val*100:.1f}%  (n={n})', va='center', fontsize=9, fontweight='bold', color='#374151')
ax1.set_title('Churn Rate by Region', fontweight='bold', fontsize=11)
ax1.xaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
ax1.set_xlim(0, 65)
style_axis(ax1)

# Acquisition Channel CLV
ax2 = fig2.add_subplot(gs2[0, 2])
ch_metrics = df.groupby('acquisition_channel').agg(
    avg_fee=('monthly_fee','mean'), churn_rate=('churned','mean')).reset_index()
ch_metrics['clv'] = ch_metrics['avg_fee'] / ch_metrics['churn_rate']
ch_metrics = ch_metrics.sort_values('clv', ascending=True)
short_names = {'Organic Search':'Organic','Paid Ads':'Paid Ads','Referral':'Referral',
               'Direct Sales':'Direct','Social Media':'Social'}
ch_metrics['short'] = ch_metrics['acquisition_channel'].map(short_names)
colors_ch = [PRIMARY if v > ch_metrics['clv'].median() else NEUTRAL for v in ch_metrics['clv']]
bars_ch = ax2.barh(ch_metrics['short'], ch_metrics['clv'],
                   color=colors_ch, edgecolor='white')
for bar, val in zip(bars_ch, ch_metrics['clv']):
    ax2.text(val+10, bar.get_y()+bar.get_height()/2,
             f'${val:,.0f}', va='center', fontsize=8, fontweight='bold', color='#374151')
ax2.set_title('Avg CLV by\nAcquisition Channel', fontweight='bold', fontsize=11)
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_currency))
style_axis(ax2)

# Churn by Tenure Cohort
ax3 = fig2.add_subplot(gs2[1, 0:2])
df['tenure_bucket'] = pd.cut(df['tenure_months'], bins=[0,3,6,12,18,24,999],
    labels=['0-3m','3-6m','6-12m','12-18m','18-24m','24m+'])
tenure_churn = df.groupby('tenure_bucket', observed=True).agg(
    churn_rate=('churned','mean'), count=('churned','count')).reset_index()
ax3.bar(range(len(tenure_churn)), tenure_churn['churn_rate']*100,
        color=[DANGER if v > 0.35 else WARNING if v > 0.25 else SUCCESS for v in tenure_churn['churn_rate']],
        edgecolor='white')
ax3.set_xticks(range(len(tenure_churn)))
ax3.set_xticklabels(tenure_churn['tenure_bucket'].astype(str), fontsize=9)
for i, (val, n) in enumerate(zip(tenure_churn['churn_rate'], tenure_churn['count'])):
    ax3.text(i, val*100+0.3, f'{val*100:.1f}%', ha='center', fontsize=8, fontweight='bold', color='#374151')
ax3.set_title('Churn Rate by Customer Tenure', fontweight='bold', fontsize=11)
ax3.set_ylabel('Churn Rate (%)')
ax3.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax3)
legend_els = [mpatches.Patch(color=SUCCESS, label='Low (<25%)'),
              mpatches.Patch(color=WARNING, label='Medium (25-35%)'),
              mpatches.Patch(color=DANGER, label='High (>35%)')]
ax3.legend(handles=legend_els, fontsize=8, loc='upper right')

# Plan + Contract heatmap-style
ax4 = fig2.add_subplot(gs2[1, 2])
pivot = df.groupby(['plan_type','contract_type'])['churned'].mean().unstack() * 100
im = ax4.imshow(pivot.values, cmap='RdYlGn_r', vmin=10, vmax=70, aspect='auto')
ax4.set_xticks(range(len(pivot.columns)))
ax4.set_xticklabels([c.title() for c in pivot.columns], fontsize=9)
ax4.set_yticks(range(len(pivot.index)))
ax4.set_yticklabels(pivot.index, fontsize=9)
for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        ax4.text(j, i, f'{pivot.values[i,j]:.1f}%', ha='center', va='center',
                 fontsize=10, fontweight='bold', color='white')
ax4.set_title('Churn Heatmap\nPlan × Contract', fontweight='bold', fontsize=11)
plt.colorbar(im, ax=ax4, label='Churn %', shrink=0.8)
fig2.savefig('/home/claude/saas_churn/python/fig2_segmentation.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close(fig2)

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 – RISK MONITORING  (2×3)
# ══════════════════════════════════════════════════════════════════════════════
fig3 = plt.figure(figsize=(18, 11), facecolor=BG)
fig3.suptitle('SaaS Churn Analysis — Risk Monitoring Dashboard',
              fontsize=16, fontweight='bold', color='#111827', y=0.98)
gs3 = GridSpec(2, 3, figure=fig3, hspace=0.45, wspace=0.38)

# Login Frequency vs Churn
ax1 = fig3.add_subplot(gs3[0, 0:2])
df['login_bucket'] = pd.cut(df['login_frequency'], bins=[0,3,7,14,20,99],
    labels=['Very Low\n(1-3)','Low\n(4-7)','Medium\n(8-14)','High\n(15-20)','Very High\n(21+)'])
lb_churn = df.groupby('login_bucket', observed=True)['churned'].mean().reset_index()
colors_lb = [DANGER if v>0.5 else WARNING if v>0.3 else SUCCESS for v in lb_churn['churned']]
bars_lb = ax1.bar(lb_churn['login_bucket'].astype(str), lb_churn['churned']*100,
                  color=colors_lb, edgecolor='white')
for bar, val in zip(bars_lb, lb_churn['churned']):
    ax1.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
             f'{val*100:.1f}%', ha='center', fontsize=9, fontweight='bold', color='#374151')
ax1.set_title('Churn Rate by Login Frequency (Key Behavioral Driver)', fontweight='bold', fontsize=11)
ax1.set_ylabel('Churn Rate (%)')
ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax1)

# Support Tickets vs Churn
ax2 = fig3.add_subplot(gs3[0, 2])
df['ticket_bucket'] = pd.cut(df['support_tickets'], bins=[-1,0,1,3,5,99],
    labels=['0','1','2-3','4-5','6+'])
tk_churn = df.groupby('ticket_bucket', observed=True)['churned'].mean().reset_index()
colors_tk = [DANGER if v>0.5 else WARNING if v>0.3 else SUCCESS for v in tk_churn['churned']]
ax2.bar(tk_churn['ticket_bucket'].astype(str), tk_churn['churned']*100,
        color=colors_tk, edgecolor='white')
for i, val in enumerate(tk_churn['churned']):
    ax2.text(i, val*100+0.5, f'{val*100:.1f}%', ha='center', fontsize=8, fontweight='bold', color='#374151')
ax2.set_title('Churn Rate by\nSupport Tickets', fontweight='bold', fontsize=11)
ax2.set_xlabel('Number of Support Tickets')
ax2.set_ylabel('Churn Rate (%)')
ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax2)

# Feature Usage vs Churn scatter
ax3 = fig3.add_subplot(gs3[1, 0])
churned_mask = df['churned'] == 1
ax3.scatter(df[~churned_mask]['feature_usage_count'], df[~churned_mask]['login_frequency'],
            alpha=0.3, s=15, color=SUCCESS, label='Active')
ax3.scatter(df[churned_mask]['feature_usage_count'], df[churned_mask]['login_frequency'],
            alpha=0.3, s=15, color=DANGER, label='Churned')
ax3.set_xlabel('Feature Usage Count')
ax3.set_ylabel('Login Frequency')
ax3.set_title('Usage Behavior:\nActive vs Churned', fontweight='bold', fontsize=11)
ax3.legend(fontsize=8)
style_axis(ax3)

# Revenue at risk by segment
ax4 = fig3.add_subplot(gs3[1, 1])
seg_rev = df[df['churned']==0].copy()
seg_rev['risk'] = np.where(seg_rev['login_frequency']<=3, 'Critical Risk',
                  np.where(seg_rev['login_frequency']<=7, 'High Risk',
                  np.where(seg_rev['login_frequency']<=14, 'Medium Risk', 'Low Risk')))
risk_rev = seg_rev.groupby('risk').agg(
    customers=('customer_id','count'), revenue=('monthly_fee','sum')).reset_index()
risk_order = ['Critical Risk','High Risk','Medium Risk','Low Risk']
risk_rev = risk_rev.set_index('risk').reindex(risk_order).reset_index()
risk_colors = [DANGER, WARNING, '#FBBF24', SUCCESS]
bars_r2 = ax4.bar(risk_rev['risk'], risk_rev['revenue'],
                   color=risk_colors, edgecolor='white')
for bar, val, n in zip(bars_r2, risk_rev['revenue'], risk_rev['customers']):
    ax4.text(bar.get_x()+bar.get_width()/2, bar.get_height()+100,
             f'${val:,.0f}\n({int(n)} cust)', ha='center', fontsize=7.5, fontweight='bold', color='#374151')
ax4.set_title('Revenue at Risk by\nActivity Segment', fontweight='bold', fontsize=11)
ax4.set_ylabel('MRR ($)')
ax4.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_currency))
ax4.tick_params(axis='x', labelsize=8)
style_axis(ax4)

# Monthly Churn Trend
ax5 = fig3.add_subplot(gs3[1, 2])
df['signup_ym'] = df['signup_date'].dt.to_period('M')
monthly = df.groupby('signup_ym').agg(
    churn_rate=('churned','mean'), cohort_size=('churned','count')).reset_index()
monthly = monthly[monthly['cohort_size'] >= 30]
x = range(len(monthly))
ax5.plot(x, monthly['churn_rate']*100, color=PRIMARY, linewidth=2.5, marker='o', markersize=5)
ax5.fill_between(x, monthly['churn_rate']*100, alpha=0.15, color=PRIMARY)
ax5.set_xticks(x[::3])
ax5.set_xticklabels([str(p) for p in monthly['signup_ym'].iloc[::3]], rotation=35, fontsize=7)
ax5.set_title('Monthly Cohort\nChurn Trend', fontweight='bold', fontsize=11)
ax5.set_ylabel('Churn Rate (%)')
ax5.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f%%'))
style_axis(ax5)

fig3.savefig('/home/claude/saas_churn/python/fig3_risk.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close(fig3)

print("All 3 charts saved successfully!")

# ── Print key metrics ──────────────────────────────────────────────────────────
total = len(df)
churn_rate = df['churned'].mean()
mrr_active = df[df['churned']==0]['monthly_fee'].sum()
mrr_lost   = df[df['churned']==1]['monthly_fee'].sum()
avg_clv    = df.groupby('acquisition_channel').apply(
    lambda g: g['monthly_fee'].mean() / g['churned'].mean() if g['churned'].mean() > 0 else 0).mean()

print(f"\n{'='*50}")
print(f"KEY METRICS SUMMARY")
print(f"{'='*50}")
print(f"Total Customers:      {total:,}")
print(f"Overall Churn Rate:   {churn_rate:.1%}")
print(f"Active MRR:           ${mrr_active:,.0f}")
print(f"Revenue Lost to Churn:${mrr_lost:,.0f}")
print(f"Avg Customer CLV:     ${avg_clv:,.0f}")

contract_churn = df.groupby('contract_type')['churned'].mean()
print(f"\nContract Churn Rates:")
for ct, rate in contract_churn.items():
    print(f"  {ct.title():10}: {rate:.1%}")

plan_churn = df.groupby('plan_type')['churned'].mean().sort_values(ascending=False)
print(f"\nPlan Churn Rates:")
for plan, rate in plan_churn.items():
    print(f"  {plan:15}: {rate:.1%}")
