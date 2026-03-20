# --- [0. 程式庫] ---
import streamlit as st
import streamlit.components.v1 as components
import json

# --- [1. 頁面配置] ---
st.set_page_config(page_title="自製粒子動力學模型", layout="wide")

st.title("🌌 自製粒子動力學模型")

st.markdown("""
    <style>
    .main { background-color: #000 !important; color: #fff !important; }
    iframe { border: none !important; }
    
    /* 賽博龐克通用霓虹容器樣式 */
    .cyber-container {
        border: 2px solid #00ffcc;
        border-radius: 4px;
        box-shadow: 0 0 15px rgba(0, 255, 204, 0.4), inset 0 0 8px rgba(0, 255, 204, 0.1);
        background: #0a0a0a;
        margin-bottom: 10px;
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    /* 標題列視覺強化 */
    .cyber-header {
        background: linear-gradient(90deg, #00ffcc33, transparent);
        color: #00ffcc;
        padding: 8px 15px;
        font-size: 13px;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 2px;
        border-bottom: 1px solid #00ffcc44;
    }
    </style>
""", unsafe_allow_html=True)

# --- [2. 側邊欄變因控制] ---
with st.sidebar:
    st.header("系統參數注入")
    n_particles = st.slider("粒子總數 (N)", 50, 300, 150)
    avg_energy = st.slider("財富分配 (T)", 50, 300, 100)
    st.divider()
    if st.button("重啟系統模擬"):
        st.rerun()

params_json = json.dumps({"n": n_particles, "init_w": avg_energy})

# --- [3. HTML/JS 整合介面] ---
html_template = """
<div style="background: #000; font-family: 'Courier New', monospace; padding: 10px; height: 1150px; box-sizing: border-box;">
    
    <div style="display: grid; grid-template-columns: 60% 38%; gap: 2%; height: 520px; margin-bottom: 25px;">
        
        <div class="cyber-container" style="border-color: #00ffcc; border: 1px solid #00ffcc; box-shadow: 0 0 15px rgba(0, 255, 204, 5); position: relative;">
            <div class="cyber-header" style="color: #00ffff !important; text-shadow: 0 0 10px #00ffff, 0 0 5px #00ffff;">🛰️ 實時粒子空間動態 (3D Space)</div>
            <div id="vpython-canvas" style="width: 100%; height: 90%; background:#050505;"></div>
            <div style="position: absolute; top: 35px; left: 15px; pointer-events: none; z-index: 100;">
                <div id="hud-display" style="color: #00ffcc; font-size: 13px; background: rgba(0,0,0,0.6); padding: 8px; border-left: 3px solid #00ffcc; line-height: 1.5;">
                    SYSTEM_MONITOR: ACTIVE<br>DETECTION_PHASE: 0
                </div>
            </div>
        </div>
        
        <div style="display: flex; flex-direction: column; gap: 15px;">
            <div class="cyber-container" style="border-color: #ff00ff; border: 1px solid #ff00ff; box-shadow: 0 0 15px rgba(255, 0, 255, 5); flex: 1;">
                <div class="cyber-header" style="color:#ff00ff; border-color:#ff00ff;">🔬 核心數據：財富分佈直方圖</div>
                <div style="padding: 10px; flex-grow: 1;"><canvas id="histChart"></canvas></div>
            </div>
            
            <div class="cyber-container" style="border-color: #ff00ff; border: 1px solid #ff00ff; box-shadow: 0 0 15px rgba(255, 0, 255, 5); flex: 1;">
                <div class="cyber-header" style="color:#ff00ff; border-color:#ff00ff;">🔬 基尼係數趨勢 (GINI INDEX EVOLUTION)</div>
                <div style="padding: 10px; flex-grow: 1; display: flex; flex-direction: column;">
                    <div style="flex-grow: 1;"><canvas id="giniChart"></canvas></div>
                    <div id="live-metrics" style="background: #000; padding: 10px; border: 1px solid #ff00ff; margin-top: 5px; font-size: 12px; color: #ff00ff; text-shadow: 0 0 5px #ff00ff;">INITIALIZING...</div>
                </div>
            </div>
        </div>
    </div>

    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; height: 220px; margin-bottom: 25px;">
        <div class="cyber-container" style="border-color: #00ffcc; border: 1px solid #00ffff; box-shadow: 0 0 15px rgba(0, 255, 255, 5);">
            <div class="cyber-header" style="color: #00ffff !important; text-shadow: 0 0 10px #00ffff, 0 0 5px #00ffff;">📈 羅倫茲曲線 (LORENZ CURVE)</div>
            <div style="flex-grow: 1; padding: 15px;"><canvas id="lorenzChart"></canvas></div>
        </div>
        
        <div class="cyber-container" style="border-color: #ffff00; border: 1px solid #ffff00; box-shadow: 0 0 15px rgba(255, 255, 0, 5);">
            <div class="cyber-header" style="color:#ffff00; border-color:#ffff0044;">📉 財富排名 (Log-Rank Analysis)</div>
            <div style="flex-grow: 1; padding: 15px;"><canvas id="logChart"></canvas></div>
        </div>
        
        <div class="cyber-container" style="border-color: #ff3366; border: 1px solid #ff3366; box-shadow: 0 0 15px rgba(255, 0, 0, 5);">
            <div class="cyber-header" style="color:#ff3366; border-color:#ff336644;">📋 系統自動日誌 (LOGS)</div>
            <div id="event-log" style="color: #ff3366; font-size: 11px; overflow-y: auto; flex-grow: 1; padding: 15px; background: #050000;"></div>
        </div>
    </div>

    <div style="text-align: center; margin-top: 10px;">
        <button onclick="exportCSV()" style="background: transparent; color: #00ffcc; border: 1px solid #00ffcc; padding: 12px 50px; cursor: pointer; font-family: 'Courier New'; font-weight: bold; text-transform: uppercase; box-shadow: 0 0 20px rgba(0, 255, 204, 0.4); transition: 0.2s;">
            📥 匯出實驗數據 (DATA EXTRACT)
        </button>
        <div id="export-msg" style="margin-top: 10px; font-size: 12px; color: #00ffcc;"></div>
    </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<script>
    const cfg = JSON_PARAMS;
    let energies = Array(cfg.n).fill(cfg.init_w);
    let giniHistory = [], timeSteps = [], startTime = Date.now();
    let csvData = [["Time(s)", "Gini_Index", "Top1_Percent", "Event"]];

    // --- 多次偵測變數 ---
    let detectionCount = 0;
    let isHighInequality = false;
    const GINI_THRESHOLD = 0.45;

    // --- 1. Three.js (粒子動畫) ---
    const scene = new THREE.Scene();
    const container = document.getElementById('vpython-canvas');
    const camera = new THREE.PerspectiveCamera(35, container.clientWidth / container.clientHeight, 1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(renderer.domElement);
    camera.position.set(280, 220, 320); camera.lookAt(0, 0, 0);

    const L = 160;
    const box = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(L,L,L)), new THREE.LineBasicMaterial({color: 0x00ffcc, opacity: 0.4}));
    scene.add(box);
    const balls = [];
    for (let i = 0; i < cfg.n; i++) {
        const mesh = new THREE.Mesh(new THREE.SphereGeometry(3, 16, 16), new THREE.MeshPhongMaterial({color: 0x00ffff, shininess: 80}));
        mesh.position.set((Math.random()-0.5)*(L-10), (Math.random()-0.5)*(L-10), (Math.random()-0.5)*(L-10));
        scene.add(mesh);
        balls.push({mesh, v: new THREE.Vector3((Math.random()-0.5)*3.5, (Math.random()-0.5)*3.5, (Math.random()-0.5)*3.5)});
    }
    scene.add(new THREE.AmbientLight(0x444444));
    const sun = new THREE.DirectionalLight(0xffffff, 0.8); sun.position.set(1, 1, 1); scene.add(sun);

    // --- 2. Chart.js (座標軸視覺強化) ---
    function getOpt(xT, yT, color='#00ffcc') {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { 
                legend: { display: false } 
            },
            scales: {
                x: { 
                    title: { display: true, text: xT, color: color, font: {weight:'bold', size: 12} },
                    ticks: { color: "#888" }, // X軸文字顏色稍微調亮
                    grid: { 
                        color: "rgba(255, 255, 255, 0.75)", // 橫豎網格線：調成帶透明度的白色，會更明顯
                        lineWidth: 1
                    },
                    border: { color: color, width: 2 } // X座標軸主線：用該圖的主色調 (青/粉/黃)
                },
                y: { 
                    title: { display: true, text: yT, color: color, font: {weight:'bold', size: 12} },
                    ticks: { color: "#888" }, // Y軸文字顏色
                    grid: { 
                        color: "rgba(255, 255, 255, 0.75)", // 網格線顏色
                        lineWidth: 1
                    },
                    border: { color: color, width: 2 } // Y座標軸主線：增加粗度
                }
            }
        };
    }

    const histChart = new Chart(document.getElementById('histChart'), {
        type: 'bar',
        data: { labels: ['0-50','51-100','101-150','151-200','201-250','251-300','301+'], datasets: [{ data: [], backgroundColor: '#ff00ff' }] },
        options: getOpt('資產 (W)', '數量 (N)', '#ff00ff')
    });
    const giniChart = new Chart(document.getElementById('giniChart'), {
        type: 'line',
        data: { labels: timeSteps, datasets: [{ data: giniHistory, borderColor: '#ff00ff', borderWidth: 3, pointRadius: 0, fill: false }] },
        options: getOpt('時間 (s)', 'Gini Index', '#ff00ff')
    });
    const lorenzChart = new Chart(document.getElementById('lorenzChart'), {
        type: 'line',
        data: { labels: [0,10,20,30,40,50,60,70,80,90,100], datasets: [{ data: [], borderColor: '#00ffcc', borderWidth: 3, fill: true, backgroundColor: 'rgba(0, 255, 204, 0.1)' }, { data: [0,10,20,30,40,50,60,70,80,90,100], borderColor: '#333', borderDash: [5,5] }] },
        options: getOpt('人口百分比 %', '財富百分比 %', '#00ffcc')
    });
    const logChart = new Chart(document.getElementById('logChart'), {
        type: 'line',
        data: { labels: Array.from({ length: cfg.n }, (_, i) => i + 1), datasets: [{ data: [], borderColor: '#ffff00', borderWidth: 3, pointRadius: 0 }] },
        options: getOpt('排名 (Rank)', '資產價值 (W)', '#ffff00')
    });

    // --- 3. 邏輯整合 ---
    function logEvent(msg, isWarning=false) {
        const el = document.getElementById('event-log');
        const time = ((Date.now() - startTime) / 1000).toFixed(1);
        el.innerHTML = `<div style="margin-bottom:8px; border-bottom:1px solid #300; padding-bottom:4px; color:${isWarning?'#ff3366':'#00ffcc'};">>> [${time}s] ${msg}</div>` + el.innerHTML;
    }

    function update() {
        const limit = L / 2;
        for (let i = 0; i < cfg.n; i++) {
            let b = balls[i]; b.mesh.position.add(b.v);
            if (Math.abs(b.mesh.position.x) > limit) b.v.x *= -1;
            if (Math.abs(b.mesh.position.y) > limit) b.v.y *= -1;
            if (Math.abs(b.mesh.position.z) > limit) b.v.z *= -1;
            for (let j = i + 1; j < cfg.n; j++) {
                if (b.mesh.position.distanceTo(balls[j].mesh.position) < 6) {
                    let total = energies[i] + energies[j];
                    let r = Math.random(); energies[i] = total * r; energies[j] = total * (1 - r);
                    let tv = b.v.clone(); b.v.copy(balls[j].v); balls[j].v.copy(tv);
                }
            }
            let w = Math.max(0.1, energies[i]);
            b.mesh.material.color.setHSL(Math.max(0, 0.6 - (w / (cfg.init_w * 4)) * 0.6), 0.9, 0.5);
            let s = Math.sqrt(w / cfg.init_w) * 1.4 + 0.3; b.mesh.scale.set(s, s, s);
        }
    }

    setInterval(() => {
        let sec = ((Date.now() - startTime) / 1000).toFixed(1);
        let sorted = [...energies].sort((a, b) => a - b);
        let sum = energies.reduce((a, b) => a + b, 0);
        let gSum = 0; sorted.forEach((v, i) => gSum += (i + 1) * v);
        let gini = (2 * gSum / (cfg.n * sum)) - (cfg.n + 1) / cfg.n;

        let top1Val = sorted.slice(-Math.ceil(cfg.n * 0.01)).reduce((a, b) => a + b, 0);
        let top1Pct = (top1Val / sum * 100).toFixed(2);
        let median = sorted[Math.floor(cfg.n / 2)].toFixed(1);

        // --- 多次偵測偵測與回落邏輯 (Schmitt Trigger) ---
        if (gini >= GINI_THRESHOLD && !isHighInequality) {
            detectionCount++;
            isHighInequality = true;
            logEvent(`⚠️ DETECTION #${detectionCount}: 平衡點偏移 (G > ${GINI_THRESHOLD})`, true);
            csvData.push([sec, gini.toFixed(4), top1Pct, `Phase_${detectionCount}_Start`]);
        } else if (gini < GINI_THRESHOLD - 0.03 && isHighInequality) {
            isHighInequality = false;
            logEvent(`✅ SYSTEM_RECOVERY: 指數回落穩定區間`);
        }

        document.getElementById('live-metrics').innerHTML = `TIME: ${sec}s | GINI: ${gini.toFixed(4)}<br>TOP 1% WEALTH: ${top1Pct}% | DETECTIONS: ${detectionCount}`;
        document.getElementById('hud-display').innerHTML = `SYSTEM_MONITOR: ACTIVE<br>DETECTION_PHASE: ${detectionCount}<br>LIVE_GINI: ${gini.toFixed(3)}`;

        // 更新圖表 (完全保留原始分類區間)
        histChart.data.datasets[0].data = [0,0,0,0,0,0,0]; 
        energies.forEach(e => { if(e<30) histChart.data.datasets[0].data[0]++; else if(e<70) histChart.data.datasets[0].data[1]++; else if(e<120) histChart.data.datasets[0].data[2]++; else if(e<180) histChart.data.datasets[0].data[3]++; else if(e<250) histChart.data.datasets[0].data[4]++; else if(e<300) histChart.data.datasets[0].data[5]++; else histChart.data.datasets[0].data[6]++; });
        histChart.update('none');
        
        giniHistory.push(gini); timeSteps.push(sec); if(giniHistory.length>50) { giniHistory.shift(); timeSteps.shift(); }
        giniChart.update('none');
        
        let lData = [0]; let cSum = 0; for (let i=1; i<=10; i++) { cSum = sorted.slice(0, Math.floor(cfg.n * (i/10))).reduce((a,b)=>a+b,0); lData.push((cSum/sum*100).toFixed(1)); }
        lorenzChart.data.datasets[0].data = lData; lorenzChart.update('none');
        
        logChart.data.datasets[0].data = [...sorted].reverse(); logChart.update('none');
    }, 500);

    window.exportCSV = function() {
        let csvContent = "data:text/csv;charset=utf-8," + csvData.map(e => e.join(",")).join("\\n");
        let link = document.createElement("a"); link.setAttribute("href", encodeURI(csvContent)); link.setAttribute("download", "collision_data.csv");
        document.body.appendChild(link); link.click();
        document.getElementById('export-msg').innerText = ">> DATA_PACK_EXTRACTED_SUCCESSFULLY";
    }

    function animate() { requestAnimationFrame(animate); update(); renderer.render(scene, camera); }
    animate();
</script>
""".replace("JSON_PARAMS", params_json)

components.html(html_template, height=900)
