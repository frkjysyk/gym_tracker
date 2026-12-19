import base64
from datetime import date, datetime
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ジム記録",
    page_icon="🏋️",
    layout="centered",
)

st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"] {
            overflow-x: hidden !important;
            max-width: 100vw !important;
        }
        .block-container {
            padding-top: 0.4rem !important;
            padding-left: 0.45rem !important;
            padding-right: 0.45rem !important;
            padding-bottom: 2rem !important;
            max-width: 460px !important;
        }
        header[data-testid="stHeader"] {
            height: 2.0rem !important;
            background: transparent !important;
        }
        div[data-testid="stHorizontalBlock"] {
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            gap: 0.28rem !important;
            width: 100% !important;
        }
        div[data-testid="stColumn"],
        div[data-testid="column"] {
            flex: 1 1 0% !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
        }
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(2)):not(:has(> div[data-testid="stColumn"]:nth-child(3))) > div[data-testid="stColumn"]:first-child,
        div[data-testid="stHorizontalBlock"]:has(> div[data-testid="column"]:nth-child(2)):not(:has(> div[data-testid="column"]:nth-child(3))) > div[data-testid="column"]:first-child {
            flex: 4 1 0% !important;
        }
        div.stButton > button {
            width: 100% !important;
            min-width: 0 !important;
            padding: 3px 1px !important;
            border-radius: 10px !important;
        }
        div.stButton > button[kind="primary"] {
            height: 2.9rem !important;
            font-size: 1.0rem !important;
            font-weight: 700 !important;
        }
        .big-step-btn div.stButton > button {
            height: 2.7rem !important;
            font-size: 1.05rem !important;
            font-weight: 800 !important;
            border: 1.5px solid #94a3b8 !important;
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }
        .val-box {
            height: 2.7rem;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #f1f5f9;
            border-radius: 8px;
            font-size: 1.15rem;
            font-weight: 800;
            color: #0f172a;
            border: 1px solid #cbd5e1;
        }
        div[data-testid="stAlert"] {
            padding: 0.4rem 0.6rem !important;
            margin-top: 0.25rem !important;
            margin-bottom: 0.25rem !important;
        }
        div[data-testid="stAlert"] p {
            font-size: 0.8rem !important;
            margin: 0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_FILE = Path("workout_log.csv")


def svg_to_data_uri(svg: str) -> str:
    b64 = base64.b64encode(svg.strip().encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


MACHINE_ICONS = {
    "ショルダープレス": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <path d="M16 42 L21 24 L35 24" stroke="#334155" stroke-width="4" fill="none" stroke-linecap="round"/>
          <circle cx="29" cy="14" r="5" fill="#0284c7"/>
          <path d="M29 19 L29 31 M29 21 L46 10" stroke="#0284c7" stroke-width="4" stroke-linecap="round"/>
          <rect x="42" y="5" width="11" height="5" rx="2" transform="rotate(-32 42 5)" fill="#e11d48"/>
        </svg>
    """),
    "チェストプレス": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 40 L19 22 L35 22" stroke="#334155" stroke-width="4" fill="none" stroke-linecap="round"/>
          <circle cx="27" cy="14" r="5" fill="#0284c7"/>
          <path d="M27 19 L27 31 M27 23 L48 23" stroke="#0284c7" stroke-width="4" stroke-linecap="round"/>
          <rect x="47" y="14" width="5" height="18" rx="2" fill="#e11d48"/>
        </svg>
    """),
    "ラットプルダウン": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <line x1="18" y1="6" x2="50" y2="6" stroke="#334155" stroke-width="4" stroke-linecap="round"/>
          <line x1="45" y1="6" x2="45" y2="42" stroke="#64748b" stroke-width="3"/>
          <rect x="41" y="20" width="8" height="12" rx="2" fill="#e11d48"/>
          <circle cx="27" cy="16" r="5" fill="#0284c7"/>
          <path d="M27 21 L27 36 M16 12 L27 22 L38 12" stroke="#0284c7" stroke-width="3.5" fill="none" stroke-linecap="round"/>
        </svg>
    """),
    "バイセプスカール": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <circle cx="25" cy="11" r="5" fill="#0284c7"/>
          <path d="M25 16 L25 38 M25 20 L36 26 L33 17" stroke="#0284c7" stroke-width="3.8" fill="none" stroke-linecap="round"/>
          <circle cx="34" cy="15" r="5" fill="#e11d48"/>
        </svg>
    """),
    "ディップス": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <line x1="16" y1="24" x2="48" y2="24" stroke="#e11d48" stroke-width="4" stroke-linecap="round"/>
          <circle cx="32" cy="12" r="5" fill="#0284c7"/>
          <path d="M32 17 L32 39 M24 24 L32 19 L40 24" stroke="#0284c7" stroke-width="3.8" fill="none" stroke-linecap="round"/>
        </svg>
    """),
    "レッグプレス": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <path d="M10 24 L23 36 L36 36" stroke="#334155" stroke-width="4" fill="none" stroke-linecap="round"/>
          <circle cx="21" cy="22" r="4.8" fill="#0284c7"/>
          <path d="M23 27 L34 34 L45 26" stroke="#0284c7" stroke-width="3.8" fill="none" stroke-linecap="round"/>
          <line x1="48" y1="16" x2="43" y2="36" stroke="#e11d48" stroke-width="5" stroke-linecap="round"/>
        </svg>
    """),
    "アブベンチ": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 38 L34 28 L50 28" stroke="#334155" stroke-width="4" fill="none" stroke-linecap="round"/>
          <path d="M23 29 L37 18" stroke="#0284c7" stroke-width="4" stroke-linecap="round"/>
          <circle cx="40" cy="15" r="4.8" fill="#e11d48"/>
        </svg>
    """),
    "トレッドミル": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <line x1="10" y1="40" x2="54" y2="40" stroke="#334155" stroke-width="4.5" stroke-linecap="round"/>
          <line x1="48" y1="40" x2="43" y2="13" stroke="#64748b" stroke-width="3.5" stroke-linecap="round"/>
          <circle cx="28" cy="13" r="4.8" fill="#0284c7"/>
          <path d="M28 18 L26 28 L19 37 M26 28 L34 36" stroke="#0284c7" stroke-width="3.8" fill="none" stroke-linecap="round"/>
        </svg>
    """),
    "バイク": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <circle cx="19" cy="34" r="8" stroke="#334155" stroke-width="3.5" fill="none"/>
          <circle cx="45" cy="34" r="8" stroke="#334155" stroke-width="3.5" fill="none"/>
          <path d="M19 34 L30 22 L45 34 M30 22 L39 15" stroke="#0284c7" stroke-width="3.8" fill="none" stroke-linecap="round"/>
          <circle cx="32" cy="11" r="4.5" fill="#e11d48"/>
        </svg>
    """),
    "アダクション": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <rect x="23" y="8" width="18" height="16" rx="4" fill="#0284c7"/>
          <path d="M12 40 L29 24 L29 41 M52 40 L35 24 L35 41" stroke="#e11d48" stroke-width="4" fill="none" stroke-linecap="round"/>
        </svg>
    """),
    "アブダクション": svg_to_data_uri("""
        <svg viewBox="0 0 64 48" xmlns="http://www.w3.org/2000/svg">
          <rect x="23" y="8" width="18" height="16" rx="4" fill="#0284c7"/>
          <path d="M29 24 L12 39 M35 24 L52 39" stroke="#0d9488" stroke-width="4" fill="none" stroke-linecap="round"/>
          <rect x="8" y="36" width="7" height="6" rx="1.5" fill="#e11d48"/>
          <rect x="49" y="36" width="7" height="6" rx="1.5" fill="#e11d48"/>
        </svg>
    """),
}

MACHINES = [
    {"name": "ショルダープレス", "short": "ショルダー", "type": "weight"},
    {"name": "チェストプレス", "short": "チェスト", "type": "weight"},
    {"name": "ラットプルダウン", "short": "ラットプル", "type": "weight"},
    {"name": "バイセプスカール", "short": "バイセプス", "type": "weight"},
    {"name": "ディップス", "short": "ディップス", "type": "weight"},
    {"name": "レッグプレス", "short": "レッグプレス", "type": "weight"},
    {"name": "アブベンチ", "short": "アブベンチ", "type": "reps_only"},
    {"name": "トレッドミル", "short": "トレッドミル", "type": "treadmill"},
    {"name": "バイク", "short": "バイク", "type": "cardio"},
    {"name": "アダクション", "short": "アダクション", "type": "weight"},
    {"name": "アブダクション", "short": "アブダクション", "type": "weight"},
]
MACHINE_NAMES = [m["name"] for m in MACHINES]
MACHINE_SHORT_MAP = {m["name"]: m["short"] for m in MACHINES}
MACHINE_TYPE_MAP = {m["name"]: m["type"] for m in MACHINES}

COLUMNS = [
    "id",
    "date",
    "timestamp",
    "machine",
    "weight_kg",
    "reps",
    "distance_km",
    "max_speed_kmh",
    "incline_pct",
    "duration_min",
]


def is_github_enabled() -> bool:
    try:
        return all(k in st.secrets for k in ["GITHUB_TOKEN", "GITHUB_REPO"])
    except Exception:
        return False


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    for col in ["weight_kg", "reps", "distance_km", "max_speed_kmh", "incline_pct", "duration_min"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df[COLUMNS]


def load_data() -> pd.DataFrame:
    # Streamlit Cloud上でSecretsが設定されている場合はGitHubから最新CSVを取得
    if is_github_enabled():
        if "cached_df" in st.session_state:
            return st.session_state["cached_df"]

        token = st.secrets["GITHUB_TOKEN"]
        repo = st.secrets["GITHUB_REPO"]
        branch = st.secrets.get("GITHUB_BRANCH", "main")
        url = f"https://api.github.com/repos/{repo}/contents/workout_log.csv?ref={branch}"
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        }
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200:
            payload = res.json()
            st.session_state["github_sha"] = payload["sha"]
            content = base64.b64decode(payload["content"]).decode("utf-8-sig")
            from io import StringIO
            df = pd.read_csv(StringIO(content), dtype={"id": str, "date": str, "machine": str})
            df = normalize_df(df)
            st.session_state["cached_df"] = df
            return df
        else:
            df = pd.DataFrame(columns=COLUMNS)
            st.session_state["cached_df"] = df
            return df

    # Macローカル動作時はローカルCSVを使用
    if not DATA_FILE.exists():
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")
        return df

    df = pd.read_csv(DATA_FILE, dtype={"id": str, "date": str, "machine": str})
    return normalize_df(df)


def save_data(df: pd.DataFrame) -> None:
    df = normalize_df(df)
    if is_github_enabled():
        st.session_state["cached_df"] = df
        token = st.secrets["GITHUB_TOKEN"]
        repo = st.secrets["GITHUB_REPO"]
        branch = st.secrets.get("GITHUB_BRANCH", "main")
        url = f"https://api.github.com/repos/{repo}/contents/workout_log.csv"
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        }
        csv_text = df.to_csv(index=False, encoding="utf-8-sig")
        b64_content = base64.b64encode(csv_text.encode("utf-8-sig")).decode("ascii")
        body = {
            "message": f"Update workout log ({datetime.now().strftime('%Y-%m-%d %H:%M')})",
            "content": b64_content,
            "branch": branch,
        }
        if "github_sha" in st.session_state:
            body["sha"] = st.session_state["github_sha"]

        res = requests.put(url, headers=headers, json=body, timeout=10)
        if res.status_code in (200, 201):
            st.session_state["github_sha"] = res.json()["content"]["sha"]
        else:
            st.error(f"GitHub保存エラー: {res.status_code}")
    else:
        df.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")


def get_personal_best(df: pd.DataFrame, machine: str) -> dict:
    m_type = MACHINE_TYPE_MAP[machine]
    sub = df[df["machine"] == machine].copy()

    if m_type == "weight":
        default = {"weight": 20, "reps": 10, "label": "最高なし（初期: 20kg × 10回）"}
        valid = sub.dropna(subset=["weight_kg"])
        if valid.empty:
            return default
        valid["reps_num"] = valid["reps"].fillna(0)
        best_row = valid.sort_values(
            by=["weight_kg", "reps_num"], ascending=[False, False]
        ).iloc[0]
        w = int(round(best_row["weight_kg"] / 5.0) * 5)
        r = int(best_row["reps_num"]) if best_row["reps_num"] > 0 else 10
        return {
            "weight": max(0, w),
            "reps": max(1, r),
            "label": f"過去最高: {w}kg × {r}回（{best_row['date']}）",
        }

    elif m_type == "reps_only":
        default = {"reps": 15, "label": "最高なし（初期: 15回）"}
        valid = sub.dropna(subset=["reps"])
        if valid.empty:
            return default
        best_reps = int(valid["reps"].max())
        return {
            "reps": max(1, best_reps),
            "label": f"過去最高: {best_reps}回",
        }

    elif m_type == "treadmill":
        default = {
            "incline": 5.0,
            "speed": 5.0,
            "duration": 15,
            "label": "最高なし（初期: 傾斜5.0% / 5.0km/h / 15分）",
        }
        incline_series = sub["incline_pct"].dropna()
        duration_series = sub["duration_min"].dropna()
        speed_series = sub["max_speed_kmh"].dropna()
        if incline_series.empty and duration_series.empty and speed_series.empty:
            return default

        best_incline = round(float(incline_series.max()), 1) if not incline_series.empty else 5.0
        best_duration = int(duration_series.max()) if not duration_series.empty else 15
        best_speed = round(float(speed_series.max()), 1) if not speed_series.empty else 5.0
        return {
            "incline": best_incline,
            "speed": best_speed,
            "duration": best_duration,
            "label": f"最高傾斜: {best_incline:.1f}% ／ 最長時間: {best_duration}分",
        }

    else:
        default = {
            "distance": 2.0,
            "speed": 8.0,
            "label": "最高なし（初期: 2.0km / 8.0km/h）",
        }
        dist_series = sub["distance_km"].dropna()
        speed_series = sub["max_speed_kmh"].dropna()
        if dist_series.empty and speed_series.empty:
            return default

        best_dist = round(float(dist_series.max()), 2) if not dist_series.empty else 2.0
        best_speed = round(float(speed_series.max()), 1) if not speed_series.empty else 8.0
        return {
            "distance": best_dist,
            "speed": best_speed,
            "label": f"最高距離: {best_dist:.2f}km ／ 最高速度: {best_speed:.1f}km/h",
        }


def get_last_record(df, machine):
    """前回の記録値を初期値として返す。無ければNone。"""
    sub = df[df["machine"] == machine]
    if sub.empty:
        return None
    row = sub.iloc[-1]
    m_type = MACHINE_TYPE_MAP[machine]
    if m_type == "weight" and pd.notna(row["weight_kg"]):
        return {"weight": int(round(row["weight_kg"] / 5.0) * 5),
                "reps": int(row["reps"]) if pd.notna(row["reps"]) else 10,
                "label": f"前回: {int(row['weight_kg'])}kg × {int(row['reps']) if pd.notna(row['reps']) else '-'}回（{row['date']}）"}
    if m_type == "reps_only" and pd.notna(row["reps"]):
        return {"reps": int(row["reps"]), "label": f"前回: {int(row['reps'])}回（{row['date']}）"}
    if m_type == "treadmill" and (pd.notna(row["incline_pct"]) or pd.notna(row["duration_min"]) or pd.notna(row["max_speed_kmh"])):
        speed = round(float(row["max_speed_kmh"]), 1) if pd.notna(row["max_speed_kmh"]) else 5.0
        if pd.notna(row["duration_min"]):
            duration = int(row["duration_min"])
        elif pd.notna(row["distance_km"]) and speed > 0:
            duration = max(1, int(round(float(row["distance_km"]) / speed * 60)))
        else:
            duration = 15
        incline = round(float(row["incline_pct"]), 1) if pd.notna(row["incline_pct"]) else 5.0
        return {"incline": incline, "speed": speed, "duration": duration,
                "label": f"前回: 傾斜{incline:.1f}% / {speed:.1f}km/h / {duration}分（{row['date']}）"}
    if m_type == "cardio" and (pd.notna(row["distance_km"]) or pd.notna(row["max_speed_kmh"])):
        return {"distance": round(float(row["distance_km"]), 2) if pd.notna(row["distance_km"]) else 2.0,
                "speed": round(float(row["max_speed_kmh"]), 1) if pd.notna(row["max_speed_kmh"]) else 8.0,
                "label": f"前回: {row['date']}"}
    return None


if "selected_machine" not in st.session_state:
    st.session_state["selected_machine"] = MACHINE_NAMES[0]

df = load_data()

tab_record, tab_history = st.tabs(["📝 記録入力", "📈 履歴・推移"])

with tab_record:
    with st.expander(f"📅 記録日: {date.today().isoformat()}（変更する場合のみ開く）"):
        selected_date = st.date_input("記録日", value=date.today(), label_visibility="collapsed")
    date_str = selected_date.isoformat()
    today_counts = df[df["date"] == date_str]["machine"].value_counts().to_dict()

    for i in range(0, len(MACHINE_NAMES), 4):
        cols = st.columns(4)
        for j in range(4):
            idx = i + j
            if idx >= len(MACHINE_NAMES):
                break
            m_name = MACHINE_NAMES[idx]
            m_short = MACHINE_SHORT_MAP[m_name]
            is_selected = st.session_state["selected_machine"] == m_name
            label = f"●{m_short}" if is_selected else m_short
            if today_counts.get(m_name):
                label += f" ✓{today_counts[m_name]}"

            with cols[j]:
                if st.button(
                    label,
                    key=f"btn_m_{m_name}",
                    use_container_width=True,
                ):
                    st.session_state["selected_machine"] = m_name
                    st.rerun()

    icon_js_map = {MACHINE_SHORT_MAP[k]: v for k, v in MACHINE_ICONS.items()}
    selected_short = MACHINE_SHORT_MAP[st.session_state["selected_machine"]]

    components.html(
        f"""
        <script>
        (function() {{
            const icons = {icon_js_map};
            const selectedShort = "{selected_short}";
            const doc = window.parent.document;

            function enforceMobileGridAndIcons() {{
                const blocks = doc.querySelectorAll('div[data-testid="stHorizontalBlock"]');
                blocks.forEach(block => {{
                    const children = Array.from(block.children);
                    if (children.length === 4) {{
                        block.style.setProperty('display', 'grid', 'important');
                        block.style.setProperty('grid-template-columns', 'repeat(4, minmax(0, 1fr))', 'important');
                        block.style.setProperty('gap', '5px', 'important');
                        block.style.setProperty('width', '100%', 'important');
                        children.forEach(col => {{
                            col.style.setProperty('width', '100%', 'important');
                            col.style.setProperty('min-width', '0', 'important');
                            col.style.setProperty('max-width', '100%', 'important');
                            col.style.setProperty('flex', 'none', 'important');
                        }});
                    }} else if (children.length === 3) {{
                        block.style.setProperty('display', 'grid', 'important');
                        block.style.setProperty('grid-template-columns', '1fr 1.2fr 1fr', 'important');
                        block.style.setProperty('gap', '6px', 'important');
                        block.style.setProperty('width', '100%', 'important');
                        children.forEach(col => {{
                            col.style.setProperty('width', '100%', 'important');
                            col.style.setProperty('min-width', '0', 'important');
                            col.style.setProperty('flex', 'none', 'important');
                        }});
                    }} else if (children.length === 2) {{
                        block.style.setProperty('display', 'grid', 'important');
                        block.style.setProperty('grid-template-columns', '4fr 1fr', 'important');
                        block.style.setProperty('gap', '6px', 'important');
                        block.style.setProperty('align-items', 'center', 'important');
                        children.forEach(col => {{
                            col.style.setProperty('width', '100%', 'important');
                            col.style.setProperty('min-width', '0', 'important');
                            col.style.setProperty('flex', 'none', 'important');
                        }});
                    }}
                }});

                const buttons = doc.querySelectorAll('div.stButton > button');
                buttons.forEach(btn => {{
                    const rawText = btn.innerText.replace('●', '').trim();
                    const iconKey = Object.keys(icons).find(k => rawText.startsWith(k));
                    if (iconKey) {{
                        btn.style.setProperty('display', 'flex', 'important');
                        btn.style.setProperty('flex-direction', 'column', 'important');
                        btn.style.setProperty('align-items', 'center', 'important');
                        btn.style.setProperty('justify-content', 'center', 'important');
                        btn.style.setProperty('width', '100%', 'important');
                        btn.style.setProperty('height', '86px', 'important');
                        btn.style.setProperty('min-height', '86px', 'important');
                        btn.style.setProperty('max-height', '86px', 'important');
                        btn.style.setProperty('padding', '4px 2px', 'important');
                        btn.style.setProperty('border-radius', '10px', 'important');
                        btn.style.setProperty('box-sizing', 'border-box', 'important');

                        if (iconKey === selectedShort) {{
                            btn.style.setProperty('border', '3px solid #0066cc', 'important');
                            btn.style.setProperty('background-color', '#e6f2ff', 'important');
                            btn.style.setProperty('color', '#004c99', 'important');
                            btn.style.setProperty('font-weight', '800', 'important');
                        }} else {{
                            btn.style.setProperty('border', '1.5px solid #cbd5e1', 'important');
                            btn.style.setProperty('background-color', '#ffffff', 'important');
                            btn.style.setProperty('color', '#1e293b', 'important');
                            btn.style.setProperty('font-weight', '600', 'important');
                        }}

                        if (!btn.querySelector('img.m-icon')) {{
                            const img = doc.createElement('img');
                            img.src = icons[iconKey];
                            img.className = 'm-icon';
                            img.style.width = '48px';
                            img.style.height = '38px';
                            img.style.marginBottom = '4px';
                            img.style.objectFit = 'contain';
                            btn.innerHTML = '';
                            btn.appendChild(img);

                            const span = doc.createElement('span');
                            span.innerText = rawText;
                            span.style.fontSize = '0.66rem';
                            span.style.lineHeight = '1.1';
                            span.style.whiteSpace = 'nowrap';
                            btn.appendChild(span);
                        }}
                    }}
                }});
            }}

            enforceMobileGridAndIcons();
            setTimeout(enforceMobileGridAndIcons, 50);
            setTimeout(enforceMobileGridAndIcons, 200);
            setTimeout(enforceMobileGridAndIcons, 500);
        }})();
        </script>
        """,
        height=0,
    )

    selected_machine = st.session_state["selected_machine"]
    m_type = MACHINE_TYPE_MAP[selected_machine]
    pb = get_personal_best(df, selected_machine)

    last_rec = get_last_record(df, selected_machine)
    today_n = today_counts.get(selected_machine, 0)
    info_parts = [f"**{selected_machine}**", f"🏆 {pb['label']}"]
    if last_rec:
        info_parts.append(last_rec["label"])
    if today_n:
        info_parts.append(f"今日{today_n}セット済み")
    st.info(" ｜ ".join(info_parts))

    init_src = last_rec if last_rec else pb
    state_key = f"{selected_machine}_{init_src['label']}"
    if st.session_state.get("last_pb_key") != state_key:
        st.session_state["last_pb_key"] = state_key
        if m_type == "weight":
            st.session_state["val_weight"] = init_src["weight"]
            st.session_state["val_reps"] = init_src["reps"]
        elif m_type == "reps_only":
            st.session_state["val_reps_only"] = init_src["reps"]
        elif m_type == "treadmill":
            st.session_state["val_incline"] = init_src["incline"]
            st.session_state["val_speed"] = init_src["speed"]
            st.session_state["val_duration"] = init_src["duration"]
        else:
            st.session_state["val_dist"] = init_src["distance"]
            st.session_state["val_speed"] = init_src["speed"]

    weight_val = None
    reps_val = None
    dist_val = None
    speed_val = None
    incline_val = None
    duration_val = None

    if m_type == "weight":
        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cw1, cw2, cw3 = st.columns(3)
        with cw1:
            if st.button("− 5kg", key="w_minus", use_container_width=True):
                st.session_state["val_weight"] = max(0, st.session_state["val_weight"] - 5)
                st.rerun()
        with cw2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_weight"]} kg</div>',
                unsafe_allow_html=True,
            )
        with cw3:
            if st.button("＋ 5kg", key="w_plus", use_container_width=True):
                st.session_state["val_weight"] = min(250, st.session_state["val_weight"] + 5)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cr1, cr2, cr3 = st.columns(3)
        with cr1:
            if st.button("− 1回", key="r_minus", use_container_width=True):
                st.session_state["val_reps"] = max(1, st.session_state["val_reps"] - 1)
                st.rerun()
        with cr2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_reps"]} 回</div>',
                unsafe_allow_html=True,
            )
        with cr3:
            if st.button("＋ 1回", key="r_plus", use_container_width=True):
                st.session_state["val_reps"] = min(200, st.session_state["val_reps"] + 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            if st.button("−10kg", key="w_minus10", use_container_width=True):
                st.session_state["val_weight"] = max(0, st.session_state["val_weight"] - 10)
                st.rerun()
        with b2:
            if st.button("＋10kg", key="w_plus10", use_container_width=True):
                st.session_state["val_weight"] = min(250, st.session_state["val_weight"] + 10)
                st.rerun()
        with b3:
            if st.button("−5回", key="r_minus5", use_container_width=True):
                st.session_state["val_reps"] = max(1, st.session_state["val_reps"] - 5)
                st.rerun()
        with b4:
            if st.button("＋5回", key="r_plus5", use_container_width=True):
                st.session_state["val_reps"] = min(200, st.session_state["val_reps"] + 5)
                st.rerun()

        weight_val = st.session_state["val_weight"]
        reps_val = st.session_state["val_reps"]

    elif m_type == "reps_only":
        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cr1, cr2, cr3 = st.columns(3)
        with cr1:
            if st.button("− 1回", key="ro_minus", use_container_width=True):
                st.session_state["val_reps_only"] = max(1, st.session_state["val_reps_only"] - 1)
                st.rerun()
        with cr2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_reps_only"]} 回</div>',
                unsafe_allow_html=True,
            )
        with cr3:
            if st.button("＋ 1回", key="ro_plus", use_container_width=True):
                st.session_state["val_reps_only"] = min(300, st.session_state["val_reps_only"] + 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            if st.button("−5回", key="ro_minus5", use_container_width=True):
                st.session_state["val_reps_only"] = max(1, st.session_state["val_reps_only"] - 5)
                st.rerun()
        with b2:
            if st.button("＋5回", key="ro_plus5", use_container_width=True):
                st.session_state["val_reps_only"] = min(300, st.session_state["val_reps_only"] + 5)
                st.rerun()
        reps_val = st.session_state["val_reps_only"]

    elif m_type == "treadmill":
        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        ci1, ci2, ci3 = st.columns(3)
        with ci1:
            if st.button("− 0.5%", key="i_minus", use_container_width=True):
                st.session_state["val_incline"] = round(max(0.0, st.session_state["val_incline"] - 0.5), 1)
                st.rerun()
        with ci2:
            st.markdown(
                f'<div class="val-box">傾斜 {st.session_state["val_incline"]:.1f}%</div>',
                unsafe_allow_html=True,
            )
        with ci3:
            if st.button("＋ 0.5%", key="i_plus", use_container_width=True):
                st.session_state["val_incline"] = round(min(25.0, st.session_state["val_incline"] + 0.5), 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cs1, cs2, cs3 = st.columns(3)
        with cs1:
            if st.button("− 0.1km/h", key="ts_minus", use_container_width=True):
                st.session_state["val_speed"] = round(max(0.0, st.session_state["val_speed"] - 0.1), 1)
                st.rerun()
        with cs2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_speed"]:.1f} km/h</div>',
                unsafe_allow_html=True,
            )
        with cs3:
            if st.button("＋ 0.1km/h", key="ts_plus", use_container_width=True):
                st.session_state["val_speed"] = round(min(25.0, st.session_state["val_speed"] + 0.1), 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        ct1, ct2, ct3 = st.columns(3)
        with ct1:
            if st.button("− 1分", key="t_minus", use_container_width=True):
                st.session_state["val_duration"] = max(1, st.session_state["val_duration"] - 1)
                st.rerun()
        with ct2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_duration"]} 分</div>',
                unsafe_allow_html=True,
            )
        with ct3:
            if st.button("＋ 1分", key="t_plus", use_container_width=True):
                st.session_state["val_duration"] = min(300, st.session_state["val_duration"] + 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            if st.button("−1%", key="i_minus1", use_container_width=True):
                st.session_state["val_incline"] = round(max(0.0, st.session_state["val_incline"] - 1.0), 1)
                st.rerun()
        with b2:
            if st.button("＋1%", key="i_plus1", use_container_width=True):
                st.session_state["val_incline"] = round(min(25.0, st.session_state["val_incline"] + 1.0), 1)
                st.rerun()
        with b3:
            if st.button("−5分", key="t_minus5", use_container_width=True):
                st.session_state["val_duration"] = max(1, st.session_state["val_duration"] - 5)
                st.rerun()
        with b4:
            if st.button("＋5分", key="t_plus5", use_container_width=True):
                st.session_state["val_duration"] = min(300, st.session_state["val_duration"] + 5)
                st.rerun()

        incline_val = st.session_state["val_incline"]
        speed_val = st.session_state["val_speed"]
        duration_val = st.session_state["val_duration"]
        dist_val = round(speed_val * duration_val / 60.0, 2)
        st.caption(f"距離換算: 約{dist_val:.2f}km")

    else:
        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cd1, cd2, cd3 = st.columns(3)
        with cd1:
            if st.button("− 0.1km", key="d_minus", use_container_width=True):
                st.session_state["val_dist"] = round(max(0.0, st.session_state["val_dist"] - 0.1), 2)
                st.rerun()
        with cd2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_dist"]:.2f} km</div>',
                unsafe_allow_html=True,
            )
        with cd3:
            if st.button("＋ 0.1km", key="d_plus", use_container_width=True):
                st.session_state["val_dist"] = round(min(100.0, st.session_state["val_dist"] + 0.1), 2)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="big-step-btn">', unsafe_allow_html=True)
        cs1, cs2, cs3 = st.columns(3)
        with cs1:
            if st.button("− 0.1km/h", key="s_minus", use_container_width=True):
                st.session_state["val_speed"] = round(max(0.0, st.session_state["val_speed"] - 0.1), 1)
                st.rerun()
        with cs2:
            st.markdown(
                f'<div class="val-box">{st.session_state["val_speed"]:.1f} km/h</div>',
                unsafe_allow_html=True,
            )
        with cs3:
            if st.button("＋ 0.1km/h", key="s_plus", use_container_width=True):
                st.session_state["val_speed"] = round(min(40.0, st.session_state["val_speed"] + 0.1), 1)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        b1, b2, b3, b4 = st.columns(4)
        with b1:
            if st.button("−0.5km", key="d_minus5", use_container_width=True):
                st.session_state["val_dist"] = round(max(0.0, st.session_state["val_dist"] - 0.5), 2)
                st.rerun()
        with b2:
            if st.button("＋0.5km", key="d_plus5", use_container_width=True):
                st.session_state["val_dist"] = round(min(100.0, st.session_state["val_dist"] + 0.5), 2)
                st.rerun()
        with b3:
            if st.button("−1km/h", key="s_minus1", use_container_width=True):
                st.session_state["val_speed"] = round(max(0.0, st.session_state["val_speed"] - 1.0), 1)
                st.rerun()
        with b4:
            if st.button("＋1km/h", key="s_plus1", use_container_width=True):
                st.session_state["val_speed"] = round(min(40.0, st.session_state["val_speed"] + 1.0), 1)
                st.rerun()

        dist_val = st.session_state["val_dist"]
        speed_val = st.session_state["val_speed"]

    if st.button("この内容で記録する", type="primary", use_container_width=True):
        now = datetime.now()
        new_row = {
            "id": now.strftime("%Y%m%d%H%M%S%f"),
            "date": date_str,
            "timestamp": now.strftime("%H:%M:%S"),
            "machine": selected_machine,
            "weight_kg": float(weight_val) if weight_val is not None else None,
            "reps": int(reps_val) if reps_val is not None else None,
            "distance_km": float(dist_val) if dist_val is not None else None,
            "max_speed_kmh": float(speed_val) if speed_val is not None else None,
            "incline_pct": float(incline_val) if incline_val is not None else None,
            "duration_min": float(duration_val) if duration_val is not None else None,
        }
        df = pd.concat([df, pd.DataFrame([new_row])[COLUMNS]], ignore_index=True)
        with st.spinner("保存中..."):
            save_data(df)
        st.session_state["last_record_id"] = new_row["id"]
        st.session_state["just_recorded"] = f"✅ {selected_machine} を記録しました！（今日{today_n + 1}セット目）"
        st.rerun()

    if st.session_state.get("just_recorded"):
        st.success(st.session_state.pop("just_recorded"))
        u1, u2 = st.columns(2)
        with u1:
            if st.button("↩️ 直前の記録を取り消す", use_container_width=True):
                df = df[df["id"] != st.session_state.get("last_record_id")]
                with st.spinner("保存中..."):
                    save_data(df)
                st.session_state["last_record_id"] = None
                st.rerun()
        with u2:
            st.caption("休憩タイマーは下から開始できます")

    st.markdown("**⏱️ 休憩タイマー**")
    t1, t2, t3 = st.columns(3)
    for col, secs in [(t1, 60), (t2, 90), (t3, 120)]:
        with col:
            if st.button(f"{secs}秒", key=f"timer_{secs}", use_container_width=True):
                st.session_state["timer_secs"] = secs
                st.session_state["timer_start"] = datetime.now().timestamp()
    if st.session_state.get("timer_start"):
        elapsed = datetime.now().timestamp() - st.session_state["timer_start"]
        remain = int(st.session_state["timer_secs"] - elapsed)
        if remain > 0:
            components.html(
                f"<div style='text-align:center;font-size:2rem;font-weight:800' id='cd'>{remain}</div>"
                f"<script>let r={remain};const el=document.getElementById('cd');"
                "const iv=setInterval(()=>{r--;if(r<=0){el.textContent='⏰ 終了！';clearInterval(iv);"
                "try{navigator.vibrate&&navigator.vibrate([200,100,200]);}catch(e){}}else{el.textContent=r;}},1000);</script>",
                height=60,
            )
        else:
            st.success("⏰ 休憩終了！次のセットへ")

    st.divider()
    st.markdown(f"**📋 {date_str} の記録**")

    day_df = df[df["date"] == date_str].copy()
    if day_df.empty:
        st.caption("この日の記録はまだありません。")
    else:
        for idx, row in day_df.iloc[::-1].iterrows():
            m_name = row["machine"]
            m_t = MACHINE_TYPE_MAP.get(m_name, "weight")
            if m_t == "weight":
                w_disp = int(row["weight_kg"]) if pd.notna(row["weight_kg"]) else 0
                r_disp = int(row["reps"]) if pd.notna(row["reps"]) else 0
                detail = f"**{w_disp}kg** × **{r_disp}回**"
            elif m_t == "reps_only":
                r_disp = int(row["reps"]) if pd.notna(row["reps"]) else 0
                detail = f"**{r_disp}回**"
            elif m_t == "treadmill":
                i_txt = f"傾斜{row['incline_pct']:.1f}%" if pd.notna(row["incline_pct"]) else "傾斜-"
                s_txt = f"{row['max_speed_kmh']:.1f}km/h" if pd.notna(row["max_speed_kmh"]) else "-"
                t_txt = f"{int(row['duration_min'])}分" if pd.notna(row["duration_min"]) else "-"
                d_txt = f"（{row['distance_km']:.2f}km）" if pd.notna(row["distance_km"]) else ""
                detail = f"**{i_txt}** ／ **{s_txt}** ／ **{t_txt}**{d_txt}"
            else:
                d_txt = f"{row['distance_km']:.2f}km" if pd.notna(row["distance_km"]) else "-"
                s_txt = f"最高 {row['max_speed_kmh']:.1f}km/h" if pd.notna(row["max_speed_kmh"]) else "-"
                detail = f"**{d_txt}** ／ **{s_txt}**"

            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"`{str(row['timestamp'])[:5]}` **{m_name}**：{detail}")
            with c2:
                if st.session_state.get("confirm_delete_id") == row["id"]:
                    if st.button("⚠️ 本当に削除", key=f"del2_{row['id']}", use_container_width=True):
                        df = df[df["id"] != row["id"]]
                        with st.spinner("保存中..."):
                            save_data(df)
                        st.session_state["confirm_delete_id"] = None
                        st.rerun()
                elif st.button("削除", key=f"del_{row['id']}", use_container_width=True):
                    st.session_state["confirm_delete_id"] = row["id"]
                    st.rerun()

with tab_history:
    if df.empty:
        st.info("まだ記録データがありません。「記録入力」タブから追加してください。")
    else:
        view_machine = st.selectbox(
            "推移を確認する機器",
            options=MACHINE_NAMES,
            index=MACHINE_NAMES.index(st.session_state["selected_machine"]),
            key="history_machine",
        )
        v_type = MACHINE_TYPE_MAP[view_machine]
        v_df = df[df["machine"] == view_machine].copy()

        if v_df.empty:
            st.caption("この機器の記録はまだありません。")
        else:
            if v_type == "weight":
                daily = (
                    v_df.groupby("date", as_index=False)["weight_kg"]
                    .max()
                    .sort_values("date")
                    .reset_index(drop=True)
                )
                daily["session"] = [f"{i+1}回({d[5:]})" for i, d in enumerate(daily["date"])]
                st.caption("最大荷重（kg）の推移（記録日ベース連続表示）")
                st.line_chart(daily.set_index("session")["weight_kg"], height=210)
                vol = v_df.copy()
                vol["volume"] = vol["weight_kg"].fillna(0) * vol["reps"].fillna(0)
                vol_daily = vol.groupby("date", as_index=False)["volume"].sum().sort_values("date").reset_index(drop=True)
                vol_daily["session"] = [f"{i+1}回({d[5:]})" for i, d in enumerate(vol_daily["date"])]
                st.caption("総ボリューム（重量×回数の合計）の推移")
                st.line_chart(vol_daily.set_index("session")["volume"], height=170)
            elif v_type == "reps_only":
                daily = (
                    v_df.groupby("date", as_index=False)["reps"]
                    .max()
                    .sort_values("date")
                    .reset_index(drop=True)
                )
                daily["session"] = [f"{i+1}回({d[5:]})" for i, d in enumerate(daily["date"])]
                st.caption("最大回数（回）の推移（記録日ベース連続表示）")
                st.line_chart(daily.set_index("session")["reps"], height=210)
            elif v_type == "treadmill":
                daily = (
                    v_df.groupby("date", as_index=False)[["incline_pct", "duration_min", "max_speed_kmh"]]
                    .max()
                    .sort_values("date")
                    .reset_index(drop=True)
                )
                daily["session"] = [f"{i+1}回({d[5:]})" for i, d in enumerate(daily["date"])]
                idx_df = daily.set_index("session")
                st.caption("傾斜（%）の推移")
                st.line_chart(idx_df["incline_pct"], height=150)
                st.caption("時間（分）の推移")
                st.line_chart(idx_df["duration_min"], height=150)
                st.caption("速度（km/h）の推移")
                st.line_chart(idx_df["max_speed_kmh"], height=150)
            else:
                daily = (
                    v_df.groupby("date", as_index=False)[["distance_km", "max_speed_kmh"]]
                    .max()
                    .sort_values("date")
                    .reset_index(drop=True)
                )
                daily["session"] = [f"{i+1}回({d[5:]})" for i, d in enumerate(daily["date"])]
                idx_df = daily.set_index("session")
                st.caption("走行距離（km）の推移")
                st.line_chart(idx_df["distance_km"], height=170)
                st.caption("最高速度（km/h）の推移")
                st.line_chart(idx_df["max_speed_kmh"], height=170)

        st.divider()
        st.markdown("**全履歴一覧（新しい順）**")
        display_df = df.iloc[::-1][
            ["date", "machine", "weight_kg", "reps", "distance_km", "max_speed_kmh", "incline_pct", "duration_min"]
        ].rename(
            columns={
                "date": "日付",
                "machine": "機器",
                "weight_kg": "荷重(kg)",
                "reps": "回数",
                "distance_km": "距離(km)",
                "max_speed_kmh": "最高速度(km/h)",
                "incline_pct": "傾斜(%)",
                "duration_min": "時間(分)",
            }
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True)
