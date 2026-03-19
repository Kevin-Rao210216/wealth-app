import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import time

# --- [1. 頁面極致配置] ---
st.set_page_config(page_title="終極社會政策實驗室", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stMetric { background: #1a1c24; padding: 15px; border-radius: 12px; border: 1px solid #3b3e4a; }
    .stAlert { background-color: #1a1c24; border: 1px solid #333; }
    </style>
""", unsafe_allow_html=True)

st.title("🏛️ 終極社會實驗室：複雜系統與全數據分析結算")
st.caption("核心引擎版本：Unified Dynamics v9.0 | 狀態：全要素模擬中")

# --- [2. 側邊欄：深度參數控制面板] ---
with st.sidebar:
    st.header("⚙️ 核心模擬參數")
    n_people = st.slider("總人口樣本 (N)", 100, 500, 200)
    tax_rate = st.slider("交易稅率 (%)", 0, 60, 20) / 100
    base_cost = st.slider("基本生存成本 (Daily Cost)", 0.1, 10.0, 1.5)
    
    st.divider()
    st.header("⚖️ 政策干預工具")
    en_ubi = st.toggle("UBI 無條件基本收入", value=False)
    ubi_amount = st.number_input("每日 UBI 撥貼金額", 0.0, 10.0, 0.8)
    en_inheritance = st.toggle("世代繼承與遺產稅", value=True)
    inheritance_tax = st.slider("遺產稅率 (%)", 0, 100, 40) / 100
    
    st.divider()
    st.header("🏚️ 社會現實因子")
    en_trap = st.toggle("貧窮陷阱 (恩格爾定律)", value=True)
    en_edu = st.toggle("教育紅利 (技能累積機制)", value=True)
    en_cpi = st.toggle("動態通膨 (CPI 波動)", value=True)
    en_rg = st.toggle("階級障礙 (r > g 資本優勢)", value=True)
    en_swan = st.toggle("黑天鵝事件 (系統隨機風險)", value=True)
    
    st.divider()
    update_speed = st.slider("更新速度 (秒/天)", 1, 10, 2)
    
    if st.button("🔄 重置全週期實驗"):
        st.session_state.clear()
        st.rerun()

# --- [3. 系統初始化 (Session State)] ---
if 'day' not in st.session_state or len(st.session_state.get('wealth', [])) != n_people:
    st.session_state.day = 0
    st.session_state.wealth = np.full(n_people, 100.0)
    st.session_state.initial_wealth = np.full(n_people, 100.0)
    st.session_state.init_ranks = np.argsort(np.argsort(st.session_state.initial_wealth))
    st.session_state.skills = np.random.uniform(0.9, 1.1, n_people)
    st.session_state.history = []
    st.session_state.events = []
    st.session_state.logs = ["📢 實驗系統初始化完成。"]

# --- [4. 關鍵佔位符：修復第一天不更新問題] ---
# 我們先挖好標題跟日誌的洞，等邏輯跑完再填進去
header_box = st.empty()
log_box = st.empty()

# --- [5. 核心經濟動力學引擎 (Engine)] ---
def run_simulation_engine():
    w = st.session_state.wealth.copy()
    s = st.session_state.skills.copy()
    day = st.session_state.day + 1
    
    # [機制 A] 世代繼承
    if en_inheritance and day % 100 == 0:
        pool = np.sum(w) * inheritance_tax
        w = w * (1 - inheritance_tax) + (pool / n_people)
        st.session_state.logs.insert(0, f"⏳ 第 {day} 天：世代交替，徵收遺產稅。")

    # [機制 B] 公共建設效益 (基於過往稅收累積)
    infra_bonus = 0
    if len(st.session_state.history) > 0:
        avg_tax = np.mean([h.get("Tax", 0) for h in st.session_state.history[-10:]])
        infra_bonus = np.clip(avg_tax / (n_people * 2.5), 0, 0.45)

    # [機制 C] UBI 補貼與教育紅利
    if en_ubi: w += ubi_amount
    if en_edu:
        s += (w / 5000) * 0.05
        s = np.clip(s, 0.5, 4.0)

    # [機制 D] 恩格爾陷阱與動態通膨
    cpi = max(0.5, np.sum(w) / (n_people * 100.0)) if en_cpi else 1.0
    daily_cost_final = base_cost * cpi * (1 - infra_bonus)
    
    ranks = np.argsort(np.argsort(w))
    multiplier = np.ones(n_people)
    if en_trap:
        multiplier[ranks < int(n_people * 0.2)] = 1.8  # 底層生存壓力加倍
        multiplier[ranks > int(n_people * 0.9)] = 0.7  # 富人邊際成本極低
    w = np.maximum(0, w - (daily_cost_final * multiplier))

    # [機制 E] 交易碰撞 (r > g 資本回報模型)
    idx = np.random.permutation(n_people)
    daily_tax_total = 0
    for k in range(0, n_people - 1, 2):
        i, j = idx[k], idx[k+1]
        p_i = (w[i] * s[i]) if en_rg else 1
        p_j = (w[j] * s[j]) if en_rg else 1
        prob_i = np.clip(p_i / (p_i + p_j), 0.1, 0.9) if (p_i + p_j) > 0 else 0.5
        
        trade_vol = (w[i] + w[j]) * 0.12
        tax = trade_vol * tax_rate
        daily_tax_total += tax
        
        outcome = np.clip(np.random.normal(prob_i, 0.1), 0, 1)
        w[i] = w[i] - (trade_vol * 0.5) + (trade_vol - tax) * outcome + (tax / n_people)
        w[j] = w[j] - (trade_vol * 0.5) + (trade_vol - tax) * (1 - outcome) + (tax / n_people)

    # [機制 F] 黑天鵝事件
    if en_swan and np.random.random() < 0.015:
        w *= 0.72
        st.session_state.events.append(day)
        st.session_state.logs.insert(0, f"⚠️ 第 {day} 天：爆發金融海嘯，系統性財富縮水！")

    # 封存數據
    sw = np.sort(w)
    st.session_state.day = day
    st.session_state.wealth = w
    st.session_state.skills = s
    st.session_state.history.append({
        "Day": day,
        "Gini": (np.sum((2*np.arange(1,n_people+1)-n_people-1)*sw))/(n_people*np.sum(w)) if np.sum(w)>0 else 1,
        "Tax": daily_tax_total,
        "Total": np.sum(w),
        "CPI": cpi,
        "Top10": np.mean(sw[-int(n_people*0.1):]),
        "Bot10": np.mean(sw[:int(n_people*0.1)])
    })

# --- [6. 執行引擎與填補佔位符] ---
run_simulation_engine()
header_box.subheader(f"📅 第 {st.session_state.day} 天 實時動態觀測")
log_box.info(f"📢 系統日誌：{st.session_state.logs[0]}")

# --- [7. UI 視覺化佈局] ---
df_hist = pd.DataFrame(st.session_state.history)
r1_c1, r1_c2 = st.columns([1, 1])

with r1_c1:
    ws_list = st.session_state.wealth.tolist()
    components.html(f"""
    <canvas id="stage" width="550" height="280" style="background:#0e1117; border-radius:15px; border:1px solid #444;"></canvas>
    <script>
        const ctx=document.getElementById('stage').getContext('2d'); const ws={ws_list};
        if(!window.pts) window.pts=Array.from({{length:{n_people}}},()=>({{x:Math.random()*550,y:Math.random()*280,vx:(Math.random()-0.5)*3,vy:(Math.random()-0.5)*3}}));
        ctx.clearRect(0,0,550,280);
        window.pts.forEach((p,i)=>{{
            p.x+=p.vx; p.y+=p.vy; if(p.x<0||p.x>550)p.vx*=-1; if(p.y<0||p.y>280)p.vy*=-1;
            ctx.beginPath(); ctx.arc(p.x,p.y,Math.sqrt(ws[i])*1.6+2,0,7);
            ctx.fillStyle=ws[i]<=0?'#444':`hsl(${{Math.max(0,140-ws[i]*0.7)}},80%,55%)`; ctx.fill();
        }});
    </script>""", height=300)

with r1_c2:
    st.write("🔄 **階級流動五分位轉移矩陣 (Q1->Q5)**")
    curr_ranks = np.argsort(np.argsort(st.session_state.wealth))
    init_ranks = st.session_state.init_ranks
    matrix = np.zeros((5, 5)); bs = n_people / 5
    for i in range(5):
        for j in range(5):
            matrix[i,j] = np.sum((init_ranks >= i*bs) & (init_ranks < (i+1)*bs) & (curr_ranks >= j*bs) & (curr_ranks < (j+1)*bs))
    fig_heat = px.imshow(matrix / bs * 100, x=['Q1','Q2','Q3','Q4','Q5'], y=['Q1','Q2','Q3','Q4','Q5'], text_auto=".1f", color_continuous_scale="Viridis", template="plotly_dark")
    fig_heat.update_layout(height=300, margin=dict(l=0,r=0,t=0,b=0))
    st.plotly_chart(fig_heat, use_container_width=True)

# --- [8. 四大分析圖表區] ---
st.divider()
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.write("📈 **基尼係數趨勢**")
    fig_g = px.line(df_hist, x="Day", y="Gini", template="plotly_dark", height=230)
    for e in st.session_state.events: fig_g.add_vline(x=e, line_dash="dash", line_color="red")
    st.plotly_chart(fig_g, use_container_width=True)
with k2:
    st.write("📊 **洛倫茲分配曲線**")
    sw = np.sort(st.session_state.wealth); cw = np.cumsum(sw)/np.sum(sw) if np.sum(sw)>0 else np.zeros(n_people)
    fig_l = go.Figure()
    fig_l.add_trace(go.Scatter(x=np.linspace(0,1,n_people), y=np.linspace(0,1,n_people), line=dict(dash='dash', color='gray')))
    fig_l.add_trace(go.Scatter(x=np.linspace(0,1,n_people), y=cw, fill='toself', line=dict(color='#00FFCC')))
    fig_l.update_layout(height=230, margin=dict(l=0,r=0,t=0,b=0), template="plotly_dark", showlegend=False)
    st.plotly_chart(fig_l, use_container_width=True)
with k3:
    st.write("🧱 **社會階層分佈**")
    lv = pd.cut(st.session_state.wealth, bins=[-1,1,50,150,500,1e6], labels=['破產','底層','中產','富裕','極富'])
    fig_p = px.bar(lv.value_counts().reindex(['破產','底層','中產','富裕','極富']), orientation='h', template="plotly_dark", height=230)
    fig_p.update_layout(margin=dict(l=0,r=0,t=0,b=0), showlegend=False)
    st.plotly_chart(fig_p, use_container_width=True)
with k4:
    st.write("📉 **兩極路徑對比**")
    fig_path = go.Figure()
    fig_path.add_trace(go.Scatter(x=df_hist["Day"], y=df_hist["Top10"], name="Top 10%", line=dict(color='#00FFCC')))
    fig_path.add_trace(go.Scatter(x=df_hist["Day"], y=df_hist["Bot10"], name="Bot 10%", line=dict(color='#FF4B4B')))
    fig_path.update_layout(height=230, template="plotly_dark", margin=dict(l=0,r=0,t=0,b=0), legend=dict(orientation="h", y=1.2))
    st.plotly_chart(fig_path, use_container_width=True)

# --- [9. 終端指標結算報告] ---
st.divider()
st.subheader("🏁 全週期政策壓力測試結算")
m1, m2, m3, m4 = st.columns(4)
m1.metric("經濟增長率", f"{((df_hist['Total'].iloc[-1]-df_hist['Total'].iloc[0])/df_hist['Total'].iloc[0])*100:.1f}%")
m2.metric("平均基尼係數", f"{df_hist['Gini'].mean():.3f}")
m3.metric("當前物價 (CPI)", f"{df_hist['CPI'].iloc[-1]:.2f}")
climbed = np.sum((init_ranks < bs) & (curr_ranks >= bs * 2)) / bs * 100
m4.metric("底層翻身成功率", f"{climbed:.1f}%")

# --- [10. 自動循環控制] ---
time.sleep(update_speed)
st.rerun()
