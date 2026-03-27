import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="European Bank Retention Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #f0f4f8; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1F3864 0%, #2E75B6 100%);
    }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label,
    [data-testid="stSidebar"] .stSlider label { color: #BDD7EE !important; }

    /* KPI Cards */
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 20px 16px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-top: 4px solid #2E75B6;
        height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .kpi-card.red   { border-top-color: #C00000; }
    .kpi-card.green { border-top-color: #70AD47; }
    .kpi-card.orange{ border-top-color: #ED7D31; }
    .kpi-card.blue  { border-top-color: #2E75B6; }
    .kpi-card.purple{ border-top-color: #7030A0; }

    .kpi-value { font-size: 28px; font-weight: 700; color: #1F3864; margin: 0; }
    .kpi-label { font-size: 12px; color: #666; margin: 4px 0 0 0; font-weight: 500; }
    .kpi-delta { font-size: 11px; margin-top: 4px; }

    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #1F3864, #2E75B6);
        color: white;
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 16px;
        font-weight: 700;
        margin: 20px 0 12px 0;
    }

    /* Page title */
    .page-title {
        background: linear-gradient(90deg, #1F3864 0%, #2E75B6 100%);
        color: white;
        padding: 24px 32px;
        border-radius: 12px;
        margin-bottom: 24px;
    }
    .page-title h1 { color: white; margin: 0; font-size: 26px; }
    .page-title p  { color: #BDD7EE; margin: 6px 0 0 0; font-size: 13px; }

    /* Insight boxes */
    .insight-box {
        background: #EBF5FB;
        border-left: 4px solid #2E75B6;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin: 8px 0;
        font-size: 13px;
        color: #1F3864;
    }
    .insight-box.warning {
        background: #FEF9E7;
        border-left-color: #ED7D31;
    }
    .insight-box.danger {
        background: #FDEDEC;
        border-left-color: #C00000;
    }
    .insight-box.success {
        background: #EAFAF1;
        border-left-color: #70AD47;
    }

    /* Chart containers */
    .chart-container {
        background: white;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 16px;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        border-radius: 8px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 6px;
        font-weight: 600;
    }

    /* Hide streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── DATA LOADING ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("European_Bank.csv")

    def engagement_profile(row):
        active = row['IsActiveMember'] == 1
        p = row['NumOfProducts']
        b = row['Balance']
        if active and p >= 2:       return 'Active Engaged'
        elif active and p == 1:     return 'Active Low-Product'
        elif not active and b > 100000: return 'Inactive High-Balance'
        else:                       return 'Inactive Disengaged'

    df['EngagementProfile'] = df.apply(engagement_profile, axis=1)
    df['RSI'] = (df['IsActiveMember']*3 + df['NumOfProducts']*2 +
                 df['HasCrCard']*1 + (df['Tenure']>3).astype(int))
    df['AgeGroup'] = pd.cut(df['Age'], bins=[0,30,40,50,60,100],
                            labels=['18-30','31-40','41-50','51-60','60+'])
    df['BalanceBand'] = pd.cut(df['Balance'],
                               bins=[-1,0,50000,100000,200000,float('inf')],
                               labels=['Zero','Low (0-50K)','Mid (50-100K)',
                                       'High (100-200K)','Very High (200K+)'])
    df['ChurnLabel'] = df['Exited'].map({1:'Churned', 0:'Retained'})
    return df

df = load_data()

# ── COLOR PALETTE ─────────────────────────────────────────────────────────────
C_BLUE   = '#2E75B6'
C_DARK   = '#1F3864'
C_RED    = '#C00000'
C_GREEN  = '#70AD47'
C_ORANGE = '#ED7D31'
C_PURPLE = '#7030A0'
C_YELLOW = '#FFC000'
CHURN_COLORS = {'Churned': C_RED, 'Retained': C_GREEN}
ENGAGEMENT_COLORS = {
    'Active Engaged':        C_GREEN,
    'Active Low-Product':    C_YELLOW,
    'Inactive Disengaged':   C_ORANGE,
    'Inactive High-Balance': C_RED,
}

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏦 European Bank")
    st.markdown("**Retention Analytics Dashboard**")
    st.markdown("---")

    st.markdown("### 🎛️ Global Filters")

    geo_options = ['All'] + sorted(df['Geography'].unique().tolist())
    selected_geo = st.selectbox("🌍 Geography", geo_options)

    gender_options = ['All', 'Male', 'Female']
    selected_gender = st.selectbox("👤 Gender", gender_options)

    age_range = st.slider("📅 Age Range", int(df['Age'].min()),
                          int(df['Age'].max()), (18, 92))

    product_range = st.slider("📦 Number of Products", 1, 4, (1, 4))

    balance_range = st.slider("💰 Balance Range (EUR)",
                              0, int(df['Balance'].max()),
                              (0, int(df['Balance'].max())),
                              step=5000)

    st.markdown("---")
    st.markdown("### 📊 Active Members Only")
    active_only = st.checkbox("Show Active Members Only", value=False)

    st.markdown("---")
    st.markdown("### 📋 About")
    st.markdown("""
    **Dataset:** European Bank CSV  
    **Records:** 10,000 Customers  
    **Variables:** 14 Features  
    **Target:** Churn (Exited)  
    **Mentor:** European Central Bank  
    """)

# ── APPLY FILTERS ─────────────────────────────────────────────────────────────
fdf = df.copy()
if selected_geo != 'All':
    fdf = fdf[fdf['Geography'] == selected_geo]
if selected_gender != 'All':
    fdf = fdf[fdf['Gender'] == selected_gender]
if active_only:
    fdf = fdf[fdf['IsActiveMember'] == 1]
fdf = fdf[
    (fdf['Age'] >= age_range[0]) & (fdf['Age'] <= age_range[1]) &
    (fdf['NumOfProducts'] >= product_range[0]) &
    (fdf['NumOfProducts'] <= product_range[1]) &
    (fdf['Balance'] >= balance_range[0]) &
    (fdf['Balance'] <= balance_range[1])
]

total    = len(fdf)
churned  = int(fdf['Exited'].sum())
retained = total - churned
churn_rate = churned / total * 100 if total > 0 else 0
avg_rsi    = fdf['RSI'].mean() if total > 0 else 0
hv_dis     = len(fdf[(fdf['Balance']>100000) & (fdf['IsActiveMember']==0)])

# ── PAGE HEADER ───────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="page-title">
  <h1>🏦 Customer Engagement &amp; Retention Analytics</h1>
  <p>European Central Bank &nbsp;|&nbsp; Internship Project 2025 &nbsp;|&nbsp;
     Showing <strong>{total:,}</strong> customers after filters applied</p>
</div>
""", unsafe_allow_html=True)

# ── KPI ROW ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.markdown(f"""<div class="kpi-card red">
        <p class="kpi-value">{churn_rate:.1f}%</p>
        <p class="kpi-label">📉 Overall Churn Rate</p>
        <p class="kpi-delta" style="color:#C00000">{churned:,} customers exited</p>
    </div>""", unsafe_allow_html=True)

with k2:
    st.markdown(f"""<div class="kpi-card green">
        <p class="kpi-value">{retained:,}</p>
        <p class="kpi-label">✅ Retained Customers</p>
        <p class="kpi-delta" style="color:#70AD47">{100-churn_rate:.1f}% retention rate</p>
    </div>""", unsafe_allow_html=True)

with k3:
    active_churn = fdf[fdf['IsActiveMember']==1]['Exited'].mean()*100 if total>0 else 0
    inactive_churn = fdf[fdf['IsActiveMember']==0]['Exited'].mean()*100 if total>0 else 0
    st.markdown(f"""<div class="kpi-card blue">
        <p class="kpi-value">{active_churn:.1f}%</p>
        <p class="kpi-label">🎯 Active Member Churn</p>
        <p class="kpi-delta" style="color:#ED7D31">Inactive: {inactive_churn:.1f}%</p>
    </div>""", unsafe_allow_html=True)

with k4:
    st.markdown(f"""<div class="kpi-card orange">
        <p class="kpi-value">{hv_dis:,}</p>
        <p class="kpi-label">💰 High-Value Disengaged</p>
        <p class="kpi-delta" style="color:#C00000">Balance &gt;100K &amp; Inactive</p>
    </div>""", unsafe_allow_html=True)

with k5:
    st.markdown(f"""<div class="kpi-card purple">
        <p class="kpi-value">{avg_rsi:.2f}</p>
        <p class="kpi-label">🔗 Avg RSI Score</p>
        <p class="kpi-delta" style="color:#7030A0">Max possible: 13</p>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🎯 Engagement Analysis",
    "📦 Product Utilization",
    "🔍 Customer Segmentation",
    "💡 Retention Strategy",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">📊 Churn Overview</div>',
                unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        # Donut chart — churn vs retained
        fig = go.Figure(go.Pie(
            labels=['Retained', 'Churned'],
            values=[retained, churned],
            hole=0.6,
            marker_colors=[C_GREEN, C_RED],
            textinfo='percent+label',
            textfont_size=12,
        ))
        fig.add_annotation(text=f"<b>{churn_rate:.1f}%</b><br>Churn",
                           x=0.5, y=0.5, font_size=16, showarrow=False,
                           font_color=C_RED)
        fig.update_layout(title='Overall Churn Distribution', height=320,
                          margin=dict(t=40,b=10,l=10,r=10),
                          showlegend=True, paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Churn by Geography bar
        geo_data = fdf.groupby('Geography')['Exited'].agg(['mean','count']).reset_index()
        geo_data.columns = ['Geography','ChurnRate','Count']
        geo_data['ChurnRate'] = geo_data['ChurnRate']*100
        fig2 = px.bar(geo_data, x='Geography', y='ChurnRate',
                      color='ChurnRate',
                      color_continuous_scale=['#70AD47','#FFC000','#C00000'],
                      text=geo_data['ChurnRate'].apply(lambda x: f'{x:.1f}%'),
                      title='Churn Rate by Geography')
        fig2.update_traces(textposition='outside')
        fig2.update_layout(height=320, margin=dict(t=40,b=10,l=10,r=10),
                           yaxis_title='Churn Rate (%)', coloraxis_showscale=False,
                           paper_bgcolor='white', plot_bgcolor='white')
        st.plotly_chart(fig2, use_container_width=True)

    with col3:
        # Churn by Gender
        gen_data = fdf.groupby('Gender')['Exited'].agg(['mean','count']).reset_index()
        gen_data.columns = ['Gender','ChurnRate','Count']
        gen_data['ChurnRate'] = gen_data['ChurnRate']*100
        fig3 = px.bar(gen_data, x='Gender', y='ChurnRate',
                      color='Gender',
                      color_discrete_map={'Female':'#C00000','Male':'#2E75B6'},
                      text=gen_data['ChurnRate'].apply(lambda x: f'{x:.1f}%'),
                      title='Churn Rate by Gender')
        fig3.update_traces(textposition='outside')
        fig3.update_layout(height=320, margin=dict(t=40,b=10,l=10,r=10),
                           yaxis_title='Churn Rate (%)', showlegend=False,
                           paper_bgcolor='white', plot_bgcolor='white')
        st.plotly_chart(fig3, use_container_width=True)

    # Age group churn
    st.markdown('<div class="section-header">📅 Churn by Age Group</div>',
                unsafe_allow_html=True)

    age_data = fdf.groupby('AgeGroup', observed=False)['Exited'].agg(['mean','count','sum']).reset_index()
    age_data.columns = ['AgeGroup','ChurnRate','Total','Churned']
    age_data['ChurnRate'] = age_data['ChurnRate']*100
    age_data = age_data.dropna(subset=['AgeGroup'])

    fig4 = go.Figure()
    colors_age = [C_GREEN if r < 20 else (C_YELLOW if r < 35 else C_RED)
                  for r in age_data['ChurnRate']]
    fig4.add_trace(go.Bar(
        x=age_data['AgeGroup'].astype(str),
        y=age_data['ChurnRate'],
        marker_color=colors_age,
        text=[f'{r:.1f}%' for r in age_data['ChurnRate']],
        textposition='outside',
        name='Churn Rate',
    ))
    fig4.add_shape(type='line', x0=-0.5, x1=4.5,
                   y0=churn_rate, y1=churn_rate,
                   line=dict(color=C_BLUE, width=2, dash='dash'))
    fig4.add_annotation(x=4, y=churn_rate+2,
                        text=f'Overall avg: {churn_rate:.1f}%',
                        font_color=C_BLUE, showarrow=False, font_size=11)
    fig4.update_layout(height=350, paper_bgcolor='white', plot_bgcolor='white',
                       yaxis_title='Churn Rate (%)', xaxis_title='Age Group',
                       margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig4, use_container_width=True)

    # Key insight
    st.markdown("""
    <div class="insight-box danger">
    🚨 <strong>Critical Insight:</strong> Customers aged 51-60 churn at 56.21% — nearly 3x the overall average.
    Pre-retirement financial restructuring is a major churn trigger that requires immediate attention.
    </div>
    <div class="insight-box warning">
    ⚠️ <strong>Gender Gap:</strong> Female customers churn at 25.07% vs 16.46% for males — an 8.6 percentage point gap
    that signals unmet needs in the female customer segment.
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — ENGAGEMENT ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">🎯 Engagement vs Churn Analysis</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Engagement profile churn
        eng_data = fdf.groupby('EngagementProfile')['Exited'].agg(['mean','count']).reset_index()
        eng_data.columns = ['Profile','ChurnRate','Count']
        eng_data['ChurnRate'] = eng_data['ChurnRate']*100
        eng_data = eng_data.sort_values('ChurnRate', ascending=True)

        fig = px.bar(eng_data, x='ChurnRate', y='Profile', orientation='h',
                     color='Profile',
                     color_discrete_map=ENGAGEMENT_COLORS,
                     text=eng_data['ChurnRate'].apply(lambda x: f'{x:.1f}%'),
                     title='Churn Rate by Engagement Profile')
        fig.update_traces(textposition='outside')
        fig.update_layout(height=350, showlegend=False,
                          paper_bgcolor='white', plot_bgcolor='white',
                          xaxis_title='Churn Rate (%)', yaxis_title='',
                          margin=dict(t=40,b=10,l=10,r=80))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Active vs Inactive donut comparison
        act_churn = fdf[fdf['IsActiveMember']==1]['Exited'].mean()*100 if len(fdf[fdf['IsActiveMember']==1])>0 else 0
        inact_churn = fdf[fdf['IsActiveMember']==0]['Exited'].mean()*100 if len(fdf[fdf['IsActiveMember']==0])>0 else 0
        act_count = len(fdf[fdf['IsActiveMember']==1])
        inact_count = len(fdf[fdf['IsActiveMember']==0])

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name='Active Members',
            x=['Active Members', 'Inactive Members'],
            y=[act_churn, inact_churn],
            marker_color=[C_GREEN, C_RED],
            text=[f'{act_churn:.1f}%\n({act_count:,} customers)',
                  f'{inact_churn:.1f}%\n({inact_count:,} customers)'],
            textposition='outside',
        ))
        fig2.update_layout(title='Active vs Inactive Member Churn',
                           height=350, showlegend=False,
                           paper_bgcolor='white', plot_bgcolor='white',
                           yaxis_title='Churn Rate (%)',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig2, use_container_width=True)

    # RSI Distribution
    st.markdown('<div class="section-header">🔗 Relationship Strength Index (RSI) Distribution</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        rsi_churn = fdf.groupby(['RSI','ChurnLabel']).size().reset_index(name='Count')
        fig3 = px.bar(rsi_churn, x='RSI', y='Count', color='ChurnLabel',
                      color_discrete_map=CHURN_COLORS, barmode='group',
                      title='RSI Score Distribution by Churn Status',
                      labels={'RSI':'RSI Score','Count':'Number of Customers'})
        fig3.update_layout(height=350, paper_bgcolor='white', plot_bgcolor='white',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        # RSI averages
        rsi_avg = fdf.groupby('ChurnLabel')['RSI'].mean().reset_index()
        st.markdown("<br><br>", unsafe_allow_html=True)
        for _, row in rsi_avg.iterrows():
            color = '#C00000' if row['ChurnLabel'] == 'Churned' else '#70AD47'
            st.markdown(f"""
            <div style="background:white;border-radius:10px;padding:20px;
                        margin:8px 0;text-align:center;
                        border-left:5px solid {color};
                        box-shadow:0 2px 8px rgba(0,0,0,0.06)">
                <div style="font-size:32px;font-weight:700;color:{color}">
                    {row['RSI']:.2f}
                </div>
                <div style="font-size:13px;color:#666;margin-top:4px">
                    Avg RSI — {row['ChurnLabel']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="insight-box">
        RSI threshold for safety: <strong>7+</strong><br>
        At-risk customers: RSI <strong>&lt; 5</strong>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="insight-box danger">
    🚨 <strong>Silent Churn Risk:</strong> 2,356 customers have Balance &gt; €100,000 but are INACTIVE.
    These high-value customers churn at 32.77% — the highest risk segment requiring immediate personal outreach.
    </div>
    <div class="insight-box success">
    ✅ <strong>Best Performing Segment:</strong> Active Engaged customers (active + 2 products) churn at only 9.66%.
    This is the target profile for all retention programmes.
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — PRODUCT UTILIZATION
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">📦 Product Depth vs Churn Rate</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        prod_data = fdf.groupby('NumOfProducts')['Exited'].agg(['mean','count','sum']).reset_index()
        prod_data.columns = ['NumProducts','ChurnRate','Total','Churned']
        prod_data['ChurnRate'] = prod_data['ChurnRate']*100
        prod_data['Retained'] = prod_data['Total'] - prod_data['Churned']
        prod_colors = [C_ORANGE, C_GREEN, C_RED, '#8B0000']

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=prod_data['NumProducts'].astype(str) + ' Product(s)',
            y=prod_data['ChurnRate'],
            marker_color=prod_colors[:len(prod_data)],
            text=[f'{r:.1f}%' for r in prod_data['ChurnRate']],
            textposition='outside',
        ))
        fig.update_layout(title='Churn Rate by Number of Products',
                          height=350, paper_bgcolor='white', plot_bgcolor='white',
                          yaxis_title='Churn Rate (%)', showlegend=False,
                          xaxis_title='Products Held',
                          margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Stacked bar — retained vs churned by product count
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name='Retained',
            x=prod_data['NumProducts'].astype(str) + ' Product(s)',
            y=prod_data['Retained'],
            marker_color=C_GREEN,
        ))
        fig2.add_trace(go.Bar(
            name='Churned',
            x=prod_data['NumProducts'].astype(str) + ' Product(s)',
            y=prod_data['Churned'],
            marker_color=C_RED,
        ))
        fig2.update_layout(title='Retained vs Churned by Products',
                           barmode='stack', height=350,
                           paper_bgcolor='white', plot_bgcolor='white',
                           yaxis_title='Number of Customers',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig2, use_container_width=True)

    # Credit Card & Balance
    st.markdown('<div class="section-header">💳 Credit Card Stickiness & Balance Impact</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        cc_data = fdf.groupby('HasCrCard')['Exited'].agg(['mean','count']).reset_index()
        cc_data.columns = ['HasCrCard','ChurnRate','Count']
        cc_data['ChurnRate'] = cc_data['ChurnRate']*100
        cc_data['Label'] = cc_data['HasCrCard'].map({1:'Has Credit Card', 0:'No Credit Card'})
        fig3 = px.bar(cc_data, x='Label', y='ChurnRate',
                      color='Label',
                      color_discrete_map={'Has Credit Card': C_BLUE, 'No Credit Card': C_ORANGE},
                      text=cc_data['ChurnRate'].apply(lambda x: f'{x:.1f}%'),
                      title='Credit Card Stickiness Score')
        fig3.update_traces(textposition='outside')
        fig3.update_layout(height=320, showlegend=False,
                           paper_bgcolor='white', plot_bgcolor='white',
                           yaxis_title='Churn Rate (%)', xaxis_title='',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        bal_data = fdf.groupby('BalanceBand', observed=False)['Exited'].agg(['mean','count']).reset_index()
        bal_data.columns = ['BalanceBand','ChurnRate','Count']
        bal_data['ChurnRate'] = bal_data['ChurnRate']*100
        bal_data = bal_data.dropna(subset=['BalanceBand'])
        fig4 = px.bar(bal_data, x='BalanceBand', y='ChurnRate',
                      color='ChurnRate',
                      color_continuous_scale=['#70AD47','#FFC000','#C00000'],
                      text=bal_data['ChurnRate'].apply(lambda x: f'{x:.1f}%'),
                      title='Churn Rate by Balance Band')
        fig4.update_traces(textposition='outside')
        fig4.update_layout(height=320, coloraxis_showscale=False,
                           paper_bgcolor='white', plot_bgcolor='white',
                           yaxis_title='Churn Rate (%)', xaxis_title='Balance Band (EUR)',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("""
    <div class="insight-box danger">
    🚨 <strong>Product Paradox:</strong> Customers with 3 products churn at 82.71% and those with 4 products churn at 100%.
    Over-bundling backfires — the sweet spot for retention is exactly <strong>2 products</strong>.
    </div>
    <div class="insight-box warning">
    ⚠️ <strong>Credit Card Myth:</strong> Having a credit card reduces churn by only 0.63 percentage points (20.18% vs 20.81%).
    Credit cards alone are NOT a retention tool — they must be part of a broader engagement strategy.
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — SEGMENTATION
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">🔍 Customer Segmentation Explorer</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Tenure churn
        tenure_data = fdf.groupby('Tenure')['Exited'].agg(['mean','count']).reset_index()
        tenure_data.columns = ['Tenure','ChurnRate','Count']
        tenure_data['ChurnRate'] = tenure_data['ChurnRate']*100
        fig = px.scatter(tenure_data, x='Tenure', y='ChurnRate', size='Count',
                         color='ChurnRate',
                         color_continuous_scale=['#70AD47','#FFC000','#C00000'],
                         title='Churn Rate vs Tenure (bubble = customer count)',
                         labels={'Tenure':'Tenure (Years)','ChurnRate':'Churn Rate (%)'})
        fig.update_layout(height=350, paper_bgcolor='white', plot_bgcolor='white',
                          coloraxis_showscale=False, margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # CreditScore distribution by churn
        fig2 = go.Figure()
        for label, color in CHURN_COLORS.items():
            subset = fdf[fdf['ChurnLabel']==label]['CreditScore']
            fig2.add_trace(go.Histogram(
                x=subset, name=label, marker_color=color,
                opacity=0.7, nbinsx=30,
            ))
        fig2.update_layout(title='Credit Score Distribution by Churn Status',
                           barmode='overlay', height=350,
                           paper_bgcolor='white', plot_bgcolor='white',
                           xaxis_title='Credit Score', yaxis_title='Count',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig2, use_container_width=True)

    # High-Value Disengaged Detector
    st.markdown('<div class="section-header">🚨 High-Value Disengaged Customer Detector</div>',
                unsafe_allow_html=True)

    balance_thresh = st.slider("Minimum Balance Threshold (EUR)",
                               10000, 200000, 100000, step=5000,
                               help="Customers above this balance who are INACTIVE")

    hv = fdf[(fdf['Balance'] > balance_thresh) & (fdf['IsActiveMember'] == 0)].copy()

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("🔴 At-Risk Customers", f"{len(hv):,}")
    with m2:
        hv_cr = hv['Exited'].mean()*100 if len(hv)>0 else 0
        st.metric("📉 Their Churn Rate", f"{hv_cr:.1f}%")
    with m3:
        st.metric("💰 Avg Balance", f"€{hv['Balance'].mean():,.0f}" if len(hv)>0 else "N/A")
    with m4:
        st.metric("📅 Avg Age", f"{hv['Age'].mean():.0f} yrs" if len(hv)>0 else "N/A")

    if len(hv) > 0:
        # Scatter: Balance vs Age colored by churn
        fig3 = px.scatter(hv, x='Age', y='Balance',
                          color='ChurnLabel',
                          color_discrete_map=CHURN_COLORS,
                          size='RSI',
                          hover_data=['Geography','Gender','NumOfProducts','CreditScore'],
                          title=f'High-Value Disengaged Customers (Balance > €{balance_thresh:,})',
                          labels={'Balance':'Account Balance (EUR)','Age':'Age (years)'})
        fig3.update_layout(height=400, paper_bgcolor='white', plot_bgcolor='white',
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig3, use_container_width=True)

        # Show sample table
        with st.expander(f"📋 View Sample At-Risk Customers ({min(10,len(hv))} shown)"):
            display_cols = ['CustomerId','Geography','Gender','Age','Balance',
                            'NumOfProducts','Tenure','RSI','ChurnLabel']
            st.dataframe(hv[display_cols].head(10).reset_index(drop=True),
                         use_container_width=True)
    else:
        st.info("No customers match this threshold with current filters.")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RETENTION STRATEGY
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">💡 Data-Driven Retention Recommendations</div>',
                unsafe_allow_html=True)

    strategies = [
        {
            "priority": "🔴 CRITICAL",
            "color": "#FDEDEC",
            "border": "#C00000",
            "segment": "Inactive High-Balance Customers",
            "stat": f"{fdf[(fdf['Balance']>100000)&(fdf['IsActiveMember']==0)]['Exited'].mean()*100:.1f}% churn rate | {len(fdf[(fdf['Balance']>100000)&(fdf['IsActiveMember']==0)]):,} customers at risk",
            "action": "💼 Assign personal relationship managers. Offer exclusive premium banking tier upgrades. Schedule proactive financial review calls.",
        },
        {
            "priority": "🔴 HIGH",
            "color": "#FEF5E7",
            "border": "#ED7D31",
            "segment": "Single-Product Customers (1 Product)",
            "stat": f"{fdf[fdf['NumOfProducts']==1]['Exited'].mean()*100:.1f}% churn rate | {len(fdf[fdf['NumOfProducts']==1]):,} customers",
            "action": "📦 Zero-fee second product offer (savings/credit card) for first year. Targeted cross-sell campaigns at renewal touchpoints.",
        },
        {
            "priority": "🔴 HIGH",
            "color": "#FEF5E7",
            "border": "#ED7D31",
            "segment": "Age 51–60 Customers",
            "stat": f"{fdf[(fdf['Age']>=51)&(fdf['Age']<=60)]['Exited'].mean()*100:.1f}% churn rate | {len(fdf[(fdf['Age']>=51)&(fdf['Age']<=60)]):,} customers",
            "action": "🧓 Launch retirement advisory services. Offer pension planning products. Dedicated financial advisor sessions for this age group.",
        },
        {
            "priority": "🟡 MEDIUM",
            "color": "#FEFDE7",
            "border": "#FFC000",
            "segment": "German Customers",
            "stat": f"{fdf[fdf['Geography']=='Germany']['Exited'].mean()*100:.1f}% churn rate | {len(fdf[fdf['Geography']=='Germany']):,} customers",
            "action": "🇩🇪 German-language digital banking support. Region-specific loyalty programmes. Local branch engagement initiatives.",
        },
        {
            "priority": "🟡 MEDIUM",
            "color": "#FEFDE7",
            "border": "#FFC000",
            "segment": "Female Customers",
            "stat": f"{fdf[fdf['Gender']=='Female']['Exited'].mean()*100:.1f}% churn rate | {len(fdf[fdf['Gender']=='Female']):,} customers",
            "action": "👩 Women-focused financial literacy programmes. Savings challenges and community banking features. Female-led advisory services.",
        },
        {
            "priority": "🟢 MAINTAIN",
            "color": "#EAFAF1",
            "border": "#70AD47",
            "segment": "Active Engaged Customers (Active + 2 Products)",
            "stat": f"{fdf[(fdf['IsActiveMember']==1)&(fdf['NumOfProducts']>=2)]['Exited'].mean()*100:.1f}% churn rate | {len(fdf[(fdf['IsActiveMember']==1)&(fdf['NumOfProducts']>=2)]):,} customers",
            "action": "⭐ Reward with loyalty points and premium status. Launch referral programmes. Recognise and celebrate long-tenure customers.",
        },
    ]

    for s in strategies:
        st.markdown(f"""
        <div style="background:{s['color']};border-left:5px solid {s['border']};
                    border-radius:0 10px 10px 0;padding:16px 20px;margin:10px 0;
                    box-shadow:0 2px 6px rgba(0,0,0,0.05)">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <span style="font-weight:700;font-size:14px;color:#1F3864">
                        {s['priority']} &nbsp; {s['segment']}
                    </span><br>
                    <span style="font-size:12px;color:#666;margin-top:4px;display:block">
                        📊 {s['stat']}
                    </span>
                </div>
            </div>
            <div style="margin-top:10px;font-size:13px;color:#333">
                {s['action']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # RSI threshold tool
    st.markdown('<div class="section-header">🎯 RSI-Based At-Risk Customer Finder</div>',
                unsafe_allow_html=True)

    rsi_thresh = st.slider("Flag customers with RSI below:", 2, 10, 5,
                           help="Lower RSI = weaker bank relationship = higher churn risk")

    at_risk = fdf[fdf['RSI'] < rsi_thresh].copy()
    at_risk_churn = at_risk['Exited'].mean()*100 if len(at_risk)>0 else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("⚠️ At-Risk Customers (RSI < threshold)", f"{len(at_risk):,}")
    c2.metric("📉 Their Churn Rate", f"{at_risk_churn:.1f}%")
    c3.metric("🔗 Avg RSI of At-Risk Group", f"{at_risk['RSI'].mean():.2f}" if len(at_risk)>0 else "N/A")

    if len(at_risk) > 0:
        rsi_geo = at_risk.groupby(['Geography','ChurnLabel']).size().reset_index(name='Count')
        fig = px.bar(rsi_geo, x='Geography', y='Count', color='ChurnLabel',
                     color_discrete_map=CHURN_COLORS, barmode='group',
                     title=f'At-Risk Customers (RSI < {rsi_thresh}) by Geography')
        fig.update_layout(height=300, paper_bgcolor='white', plot_bgcolor='white',
                          margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#888;font-size:12px;padding:10px">
    🏦 European Bank Customer Retention Analytics &nbsp;|&nbsp;
    Internship Project 2025 &nbsp;|&nbsp;
    Mentor: European Central Bank &nbsp;|&nbsp;
    Built with Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
