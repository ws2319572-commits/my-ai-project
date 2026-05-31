import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="投資計算器",
    page_icon="💰",
    layout="wide",
)

# ── 全域樣式 ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* 深色漸層背景 */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #141e30 50%, #0f0c29 100%);
    min-height: 100vh;
}

/* 側邊欄 */
section[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04);
    border-right: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* 主標題動態漸層 */
.hero-title {
    background: linear-gradient(90deg, #f6d365, #fda085, #f093fb, #f5576c, #4facfe, #00f2fe);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 3rem;
    font-weight: 900;
    letter-spacing: -2px;
    animation: shimmer 6s ease infinite;
    line-height: 1.1;
    margin-bottom: 0.2rem;
}
@keyframes shimmer {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.hero-sub {
    color: rgba(226,232,240,0.55);
    font-size: 1rem;
    font-weight: 300;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* 玻璃擬態結果卡片 */
.glass-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 20px;
    padding: 28px 24px;
    backdrop-filter: blur(16px);
    text-align: center;
    transition: transform 0.2s, box-shadow 0.2s;
}
.glass-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 20px 60px rgba(0,0,0,0.4);
}
.card-label {
    color: rgba(226,232,240,0.55);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.card-value {
    color: #ffffff;
    font-size: 1.9rem;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.1;
}
.card-delta-pos { color: #34d399; font-size: 0.9rem; font-weight: 600; margin-top: 6px; }
.card-delta-neg { color: #f87171; font-size: 0.9rem; font-weight: 600; margin-top: 6px; }
.card-delta-neu { color: rgba(226,232,240,0.4); font-size: 0.9rem; margin-top: 6px; }

/* 分隔線 */
.divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
    margin: 2rem 0;
}

/* 模式標題 */
.mode-header {
    font-size: 1.5rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* Streamlit 元件重寫 */
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    font-size: 1rem !important;
    padding: 10px 14px !important;
}
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextInput"] input:focus {
    border-color: #4facfe !important;
    box-shadow: 0 0 0 3px rgba(79,172,254,0.2) !important;
}
.stSlider [data-testid="stSlider"] {
    color: #4facfe;
}
div[data-testid="stSelectbox"] > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
}
label[data-testid="stWidgetLabel"] p,
.stRadio label,
.stSelectbox label {
    color: rgba(226,232,240,0.75) !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
}
[data-testid="stRadio"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 8px 14px;
    margin: 3px 0;
    transition: all 0.2s;
}
[data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: rgba(79,172,254,0.12);
    border-color: #4facfe;
}
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 14px !important;
}
.stDataFrame { border-radius: 12px; overflow: hidden; }
p { color: #e2e8f0; }
</style>
""", unsafe_allow_html=True)


def fmt(n, prefix="$", suffix=" 元"):
    return f"{prefix}{n:,.0f}{suffix}"

def card(label, value, delta=None, delta_type="pos"):
    delta_html = ""
    if delta is not None:
        cls = f"card-delta-{delta_type}"
        delta_html = f'<div class="{cls}">{delta}</div>'
    return f"""
    <div class="glass-card">
        <div class="card-label">{label}</div>
        <div class="card-value">{value}</div>
        {delta_html}
    </div>"""

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.03)",
    font=dict(color="#94a3b8", family="Inter"),
    title_font=dict(color="#e2e8f0", size=16, family="Inter"),
    xaxis=dict(gridcolor="rgba(255,255,255,0.07)", color="#64748b", zerolinecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.07)", color="#64748b", tickformat=",.0f", zerolinecolor="rgba(255,255,255,0.1)"),
    hovermode="x unified",
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8")),
    margin=dict(t=50, b=40, l=10, r=10),
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 投資計算器")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    mode = st.radio(
        "選擇計算功能",
        ["📈 複利計算", "💹 投資報酬率 (ROI)", "📅 定期定額 (DCA)", "⚖️ 多方案比較"],
        label_visibility="collapsed",
    )
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Hero 標題 ─────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">Investment<br>Calculator</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">複利 · 報酬率 · 定期定額 · 多方案比較</div>', unsafe_allow_html=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# 模式 1：複利計算
# ═══════════════════════════════════════════════════════════════════════
if mode == "📈 複利計算":
    with st.sidebar:
        st.markdown("#### 📈 複利參數")
        principal = st.number_input("本金（元）", min_value=0, value=1_000_000, step=100_000, format="%d")
        st.slider("← 快速調整本金（萬）", 1, 5000,
                  max(1, principal // 10_000), key="_p_slide",
                  on_change=lambda: None)
        rate = st.number_input("年化報酬率（%）", min_value=0.01, max_value=100.0, value=7.0, step=0.5)
        st.slider("← 快速調整報酬率", 0.5, 30.0, min(30.0, rate), step=0.5, key="_r_slide")
        years = st.number_input("投資年數", min_value=1, max_value=100, value=20, step=1)
        n_label = st.selectbox("複利頻率", ["年複利（1 次）", "季複利（4 次）", "月複利（12 次）", "日複利（365 次）"])
        n = {"年複利（1 次）": 1, "季複利（4 次）": 4, "月複利（12 次）": 12, "日複利（365 次）": 365}[n_label]

    r        = rate / 100
    amount   = principal * (1 + r / n) ** (n * years)
    interest = amount - principal
    roi      = interest / principal * 100

    st.markdown('<div class="mode-header">📈 複利計算結果</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(card("本金", fmt(principal), "初始投入", "neu"), unsafe_allow_html=True)
    c2.markdown(card("最終金額", fmt(amount), f"↑ {fmt(interest, '', ' 元')}", "pos"), unsafe_allow_html=True)
    c3.markdown(card("利息收益", fmt(interest), f"複利 {n_label[:3]}", "pos"), unsafe_allow_html=True)
    c4.markdown(card("總報酬率", f"{roi:.1f}%", f"{years} 年後", "pos"), unsafe_allow_html=True)

    ys   = list(range(0, years + 1))
    vals = [principal * (1 + r / n) ** (n * y) for y in ys]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ys, y=vals, mode="lines",
        name="資產總值",
        line=dict(color="#4facfe", width=3),
        fill="tozeroy",
        fillcolor="rgba(79,172,254,0.08)",
    ))
    fig.add_hline(y=principal, line_dash="dash", line_color="rgba(255,255,255,0.25)",
                  annotation_text="本金", annotation_font_color="#94a3b8")
    fig.update_layout(title="資產成長曲線", **CHART_LAYOUT)
    st.plotly_chart(fig, width="stretch")

    with st.expander("📋 逐年明細"):
        df = pd.DataFrame({
            "年份": ys,
            "資產總值": [round(v) for v in vals],
            "利息": [round(v - principal) for v in vals],
            "報酬率 (%)": [round((v - principal) / principal * 100, 2) for v in vals],
        }).set_index("年份")
        st.dataframe(df.style.format({"資產總值": "{:,.0f}", "利息": "{:,.0f}", "報酬率 (%)": "{:.2f}%"}),
                     width="stretch")

# ═══════════════════════════════════════════════════════════════════════
# 模式 2：投資報酬率 ROI
# ═══════════════════════════════════════════════════════════════════════
elif mode == "💹 投資報酬率 (ROI)":
    with st.sidebar:
        st.markdown("#### 💹 ROI 參數")
        cost = st.number_input("投資成本（元）", min_value=1, value=1_000_000, step=100_000, format="%d")
        st.slider("← 快速調整成本（萬）", 1, 5000, max(1, cost // 10_000), key="_c_slide")
        gain = st.number_input("回收金額（元）", min_value=1, value=2_000_000, step=100_000, format="%d")
        st.slider("← 快速調整回收（萬）", 1, 10000, max(1, gain // 10_000), key="_g_slide")
        hold_years = st.number_input("持有年數", min_value=1, max_value=100, value=10, step=1)

    net_profit = gain - cost
    roi        = net_profit / cost * 100
    annualized = ((gain / cost) ** (1 / hold_years) - 1) * 100 if hold_years > 0 else 0
    delta_type = "pos" if net_profit >= 0 else "neg"

    st.markdown('<div class="mode-header">💹 投資報酬率結果</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(card("投資成本", fmt(cost), "初始投入", "neu"), unsafe_allow_html=True)
    c2.markdown(card("回收金額", fmt(gain), f"{'↑' if net_profit>=0 else '↓'} {fmt(abs(net_profit), '', ' 元')}", delta_type), unsafe_allow_html=True)
    c3.markdown(card("總 ROI", f"{roi:.1f}%", f"淨利 {fmt(net_profit, '', ' 元')}", delta_type), unsafe_allow_html=True)
    c4.markdown(card("年化報酬率", f"{annualized:.2f}%", f"持有 {hold_years} 年", "pos"), unsafe_allow_html=True)

    r_ann = annualized / 100
    ys    = list(range(0, hold_years + 1))
    vals  = [cost * (1 + r_ann) ** y for y in ys]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ys, y=vals, mode="lines",
        name="年化成長模擬",
        line=dict(color="#00f2fe", width=3),
        fill="tozeroy",
        fillcolor="rgba(0,242,254,0.07)",
    ))
    fig.add_scatter(
        x=[hold_years], y=[gain],
        mode="markers",
        marker=dict(color="#f6d365", size=16, symbol="star",
                    line=dict(color="#fda085", width=2)),
        name="實際回收金額",
    )
    fig.add_hline(y=cost, line_dash="dash", line_color="rgba(255,255,255,0.25)",
                  annotation_text="投資成本", annotation_font_color="#94a3b8")
    fig.update_layout(title="年化成長模擬曲線", **CHART_LAYOUT)
    st.plotly_chart(fig, width="stretch")

# ═══════════════════════════════════════════════════════════════════════
# 模式 3：定期定額 DCA
# ═══════════════════════════════════════════════════════════════════════
elif mode == "📅 定期定額 (DCA)":
    with st.sidebar:
        st.markdown("#### 📅 DCA 參數")
        principal = st.number_input("初始本金（元）", min_value=0, value=100_000, step=10_000, format="%d")
        monthly   = st.number_input("每月投入（元）", min_value=0, value=10_000, step=1_000, format="%d")
        st.slider("← 快速調整月投入", 1000, 100_000, max(1000, monthly), step=1000, key="_m_slide")
        rate  = st.number_input("年化報酬率（%）", min_value=0.01, max_value=100.0, value=7.0, step=0.5)
        st.slider("← 快速調整報酬率", 0.5, 30.0, min(30.0, rate), step=0.5, key="_r2_slide")
        years = st.number_input("投資年數", min_value=1, max_value=100, value=20, step=1)

    monthly_rate   = rate / 100 / 12
    months         = int(years) * 12
    total_invested = principal + monthly * months
    principal_fv   = principal * (1 + monthly_rate) ** months
    dca_fv = (monthly * ((1 + monthly_rate) ** months - 1) / monthly_rate
              if monthly_rate > 0 else monthly * months)
    final_amount = principal_fv + dca_fv
    total_profit = final_amount - total_invested
    total_roi    = total_profit / total_invested * 100 if total_invested > 0 else 0

    st.markdown('<div class="mode-header">📅 定期定額計算結果</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(card("總投入資金", fmt(total_invested), f"每月 {fmt(monthly, '', ' 元')}", "neu"), unsafe_allow_html=True)
    c2.markdown(card("最終資產", fmt(final_amount), f"↑ {fmt(total_profit, '', ' 元')}", "pos"), unsafe_allow_html=True)
    c3.markdown(card("投資獲利", fmt(total_profit), f"複利效應", "pos"), unsafe_allow_html=True)
    c4.markdown(card("總報酬率", f"{total_roi:.1f}%", f"{int(years)} 年後", "pos"), unsafe_allow_html=True)

    rows = []
    for yr in range(0, int(years) + 1):
        m  = yr * 12
        pv = principal * (1 + monthly_rate) ** m
        dv = (monthly * ((1 + monthly_rate) ** m - 1) / monthly_rate
              if monthly_rate > 0 else monthly * m)
        rows.append({"年份": yr, "累計投入": principal + monthly * m, "資產總值": pv + dv})
    df = pd.DataFrame(rows)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["年份"], y=df["累計投入"],
        name="累計投入",
        fill="tozeroy",
        fillcolor="rgba(102,126,234,0.2)",
        line=dict(color="#667eea", width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["年份"], y=df["資產總值"],
        name="資產總值",
        fill="tonexty",
        fillcolor="rgba(0,242,254,0.2)",
        line=dict(color="#00f2fe", width=3),
    ))
    fig.update_layout(title="資產成長 vs 累計投入", **CHART_LAYOUT)
    st.plotly_chart(fig, width="stretch")

    with st.expander("📋 逐年明細"):
        detail = df.copy()
        detail["獲利"]   = detail["資產總值"] - detail["累計投入"]
        detail["報酬率 (%)"] = (detail["獲利"] / detail["累計投入"].replace(0, 1) * 100).round(2)
        st.dataframe(
            detail.set_index("年份").style.format({
                "累計投入": "{:,.0f}", "資產總值": "{:,.0f}",
                "獲利": "{:,.0f}", "報酬率 (%)": "{:.2f}%",
            }),
            width="stretch",
        )

# ═══════════════════════════════════════════════════════════════════════
# 模式 4：多方案比較
# ═══════════════════════════════════════════════════════════════════════
elif mode == "⚖️ 多方案比較":
    DEFAULT_NAMES = ["保守型", "穩健型", "積極型", "高風險型", "激進型"]
    DEFAULT_RATES = [3.0, 7.0, 12.0, 18.0, 25.0]
    COLORS = ["#4facfe", "#00f2fe", "#f6d365", "#fda085", "#f093fb"]

    with st.sidebar:
        st.markdown("#### ⚖️ 比較參數")
        principal   = st.number_input("本金（元）", min_value=1, value=1_000_000, step=100_000, format="%d")
        years       = st.number_input("投資年數", min_value=1, max_value=100, value=20, step=1)
        n_scenarios = st.slider("比較方案數", 2, 5, 3)

        names, rates = [], []
        for i in range(n_scenarios):
            st.markdown(f"**── 方案 {i+1} ──**")
            names.append(st.text_input("名稱", value=DEFAULT_NAMES[i], key=f"n{i}"))
            rates.append(st.number_input(f"年利率（%）", min_value=0.01, max_value=100.0,
                                          value=DEFAULT_RATES[i], step=0.5, key=f"r{i}"))

    st.markdown('<div class="mode-header">⚖️ 多方案比較結果</div>', unsafe_allow_html=True)
    results = []
    cols = st.columns(n_scenarios)
    for i, (name, rate) in enumerate(zip(names, rates)):
        amt = principal * (1 + rate / 100) ** int(years)
        roi = (amt - principal) / principal * 100
        cols[i].markdown(card(name, fmt(amt), f"↑ {roi:.1f}%", "pos"), unsafe_allow_html=True)
        results.append({"方案": name, "年利率 (%)": rate, "最終金額 (元)": round(amt), "總報酬率 (%)": round(roi, 2)})

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    fig = go.Figure()
    ys = list(range(0, int(years) + 1))
    for i, (name, rate) in enumerate(zip(names, rates)):
        r    = rate / 100
        vals = [principal * (1 + r) ** y for y in ys]
        fig.add_trace(go.Scatter(
            x=ys, y=vals,
            name=f"{name}（{rate}%）",
            line=dict(color=COLORS[i % len(COLORS)], width=3),
        ))
    fig.add_hline(y=principal, line_dash="dash", line_color="rgba(255,255,255,0.25)",
                  annotation_text="本金", annotation_font_color="#94a3b8")
    layout = {**CHART_LAYOUT, "legend": dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8"),
                                              orientation="h", y=-0.15)}
    fig.update_layout(title="各方案資產成長比較", **layout)
    st.plotly_chart(fig, width="stretch")

    st.dataframe(
        pd.DataFrame(results).style.format({
            "年利率 (%)": "{:.1f}%",
            "最終金額 (元)": "{:,.0f}",
            "總報酬率 (%)": "{:.2f}%",
        }).background_gradient(subset=["總報酬率 (%)"], cmap="Blues"),
        width="stretch",
        hide_index=True,
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown(
    '<p style="text-align:center;color:rgba(148,163,184,0.4);font-size:0.8rem;letter-spacing:2px;">'
    'INVESTMENT CALCULATOR · streamlit run calculator.py</p>',
    unsafe_allow_html=True,
)
