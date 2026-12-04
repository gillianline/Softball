import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import re
import plotly.graph_objects as go
from datetime import datetime, date

# --- 1. PAGE CONFIG ---
st.set_page_config(page_title="Softball Performance Dashboard", layout="wide")

# --- 2. PASSWORD GATE ---
def check_password():
    def password_entered():
        if st.session_state["password"] == st.secrets.get("password", ""):
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Enter Password to Access Dashboard", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Enter Password to Access Dashboard", type="password", on_change=password_entered, key="password")
        st.error("Password incorrect")
        return False
    else:
        return True

# --- MAIN APP EXECUTION ---
if check_password():

    # --- 3. CUSTOM CSS THEME ---
    st.markdown("""
        <style>
        .stApp { 
            background-color: #FFFFFF; 
            color: #1D1D1F; 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
        }
        
        /* Athlete Banner */
        .athlete-banner {
            background: linear-gradient(90deg, #F8FAFC 0%, #FFFFFF 100%); 
            padding: 16px 20px; 
            border-radius: 12px;
            border: 1px solid #E2E8F0;
            border-left: 6px solid #FF8200; 
            margin-bottom: 18px;
            display: flex; 
            align-items: center; 
            justify-content: space-between;
            box-shadow: 0 2px 6px rgba(0,0,0,0.03);
        }
        .athlete-info { display: flex; align-items: center; }
        .player-photo { 
            border-radius: 50%; 
            width: 78px; 
            height: 78px; 
            object-fit: cover; 
            border: 3px solid #2F80ED; 
            margin-right: 18px; 
            background-color: #FFFFFF;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        }
        .athlete-name { margin: 0; font-size: 24px; font-weight: 800; color: #1D1D1F; letter-spacing: -0.3px; }
        .athlete-sub { margin: 4px 0 0 0; color: #2F80ED; font-weight: 700; font-size: 13px; letter-spacing: 0.3px; }
        
        /* Section Typography & Dividers */
        .section-header {
            color: #2F80ED; 
            font-size: 18px; 
            font-weight: 800; 
            letter-spacing: 0.5px;
            text-transform: uppercase; 
            margin-top: 6px; 
            margin-bottom: 2px;
        }
        .sub-header-title {
            color: #1D1D1F;
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .section-divider { 
            height: 3px; 
            background-color: #FF8200; 
            margin-top: 4px;
            margin-bottom: 16px; 
            border-radius: 2px; 
        }
        
        /* KPI / Metric Cards */
        .catapult-card {
            background: #F8F9FA; 
            border: 1px solid #EAEAEA; 
            border-top: 4px solid #FF8200;
            border-radius: 8px; 
            padding: 10px 12px; 
            text-align: center; 
            margin-bottom: 12px;
        }
        .catapult-card h5 { 
            margin: 0; 
            color: #6C757D; 
            font-size: 11px; 
            text-transform: uppercase; 
            letter-spacing: 0.5px; 
        }
        .catapult-card h3 { 
            margin: 4px 0 2px 0; 
            font-size: 22px; 
            font-weight: 800; 
            color: #1D1D1F; 
        }
        .catapult-card p { 
            margin: 0; 
            font-size: 11px; 
            color: #2F80ED; 
            font-weight: 700; 
        }

        /* Assessment Cards */
        .assessment-card {
            background: #FFFFFF; 
            border: 1px solid #EAEAEA; 
            border-radius: 8px;
            padding: 12px 16px; 
            margin-bottom: 12px; 
            position: relative;
            box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        }
        .border-orange { border-left: 5px solid #FF8200; }
        .border-blue { border-left: 5px solid #4895DB; }

        .card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
        .card-title-wrap { display: flex; align-items: center; gap: 8px; }
        .badge-num {
            width: 22px; 
            height: 22px; 
            border-radius: 5px; 
            color: #FFFFFF;
            font-weight: 800; 
            font-size: 12px; 
            display: inline-flex;
            align-items: center; 
            justify-content: center;
        }
        .badge-orange { background-color: #FF8200; }
        .badge-blue { background-color: #4895DB; }

        .card-title { font-weight: 800; font-size: 13px; color: #1D1D1F; text-transform: uppercase; letter-spacing: 0.5px; margin: 0; }
        .card-date { font-size: 11.5px; color: #6C757D; font-weight: 600; }
        .card-metrics { font-size: 13px; color: #333333; line-height: 1.4; }

        /* Custom Styled Coach Tables */
        .table-container {
            border: 1px solid #E5E7EB;
            border-radius: 10px;
            overflow: hidden;
            margin-top: 8px;
            margin-bottom: 20px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
        }
        .coach-table { 
            width: 100%; 
            border-collapse: collapse; 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
            text-align: center; 
        }
        .coach-table th { 
            background-color: #F8FAFC; 
            padding: 10px 12px; 
            border-bottom: 1px solid #E2E8F0; 
            color: #475569; 
            font-weight: 700; 
            font-size: 11px; 
            text-transform: uppercase; 
            letter-spacing: 0.5px; 
        }
        .coach-table td { 
            padding: 8px 12px; 
            border-bottom: 1px solid #F1F5F9; 
            font-size: 12.5px; 
            color: #1E293B; 
        }
        .coach-table tr:last-child td { border-bottom: none; }
        .coach-table tr:nth-child(even) { background-color: #FAFAFA; }
        .coach-table tr:hover { background-color: #F1F5F9; transition: background-color 0.15s ease-in-out; }

        /* Metric Legend / Description Cards */
        .legend-card {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 12px 14px;
            margin-bottom: 12px;
            height: 100%;
        }
        .legend-title {
            font-size: 12px;
            font-weight: 800;
            color: #0F172A;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
        }
        .legend-desc {
            font-size: 12px;
            color: #475569;
            line-height: 1.45;
        }
        
        #MainMenu, footer, header { visibility: hidden; }

        /* --- PRINT OPTIMIZATION --- */
        @media print {
            div[data-testid="stHorizontalBlock"]:has(button), 
            div[data-testid="stHorizontalBlock"]:has(.stSelectbox),
            div[data-testid="stRadio"],
            iframe,
            .no-print { 
                display: none !important; 
            }
            [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], 
            .stApp > header, footer, #MainMenu {
                display: none !important;
            }
            [data-testid="stTabs"] [data-baseweb="tab-list"] {
                display: none !important;
            }

            .stApp, .main, .block-container, 
            div[data-testid="stTabs"] > div, 
            div[data-testid="stTabs"] [data-baseweb="tab-panel"] {
                overflow: visible !important;
                height: auto !important;
                max-height: none !important;
                display: block !important;
            }
            
            div[style*="overflow-y: auto"], div[style*="height: 420px"] {
                overflow: visible !important;
                height: auto !important;
                max-height: none !important;
            }

            * {
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }
            .athlete-banner, .catapult-card, .assessment-card, .legend-card, .js-plotly-plot, .styled-team-container {
                page-break-inside: avoid !important;
                break-inside: avoid !important;
                margin-bottom: 20px !important;
            }
            .main .block-container {
                max-width: 100% !important;
                padding-top: 0 !important;
                padding-left: 0 !important;
                padding-right: 0 !important;
                margin-top: 0 !important;
            }
        }
        </style>
    """, unsafe_allow_html=True)

    # Clean numeric helper
    def clean_num_series(series):
        if series is None:
            return pd.Series(dtype=float)
        return series.astype(str).apply(
            lambda x: re.findall(r"[-+]?\d*\.?\d+", str(x))[0] if re.findall(r"[-+]?\d*\.?\d+", str(x)) else np.nan
        ).astype(float)

    # Bilateral Asymmetry Badge Helper
    def get_asym_badge(l_val, r_val, is_degrees=False):
        if pd.isna(l_val) or pd.isna(r_val) or max(l_val, r_val) == 0:
            return ""
        if is_degrees:
            diff = abs(l_val - r_val)
            dom = "L" if l_val > r_val else "R"
            if diff >= 10:
                return f"<span style='background:#FEE2E2; color:#B91C1C; padding:2px 7px; border-radius:10px; font-size:10px; font-weight:800; margin-left:8px;'>{diff:.1f}° Gap ({dom} &gt;)</span>"
            return f"<span style='background:#DCFCE7; color:#15803D; padding:2px 7px; border-radius:10px; font-size:10px; font-weight:700; margin-left:8px;'>{diff:.1f}° Diff</span>"
        else:
            asym = (abs(l_val - r_val) / max(l_val, r_val)) * 100
            dom = "L" if l_val > r_val else "R"
            if asym >= 15:
                return f"<span style='background:#FEE2E2; color:#B91C1C; padding:2px 7px; border-radius:10px; font-size:10px; font-weight:800; margin-left:8px;'>! {asym:.1f}% Asym ({dom} &gt;)</span>"
            elif asym >= 10:
                return f"<span style='background:#FEF3C7; color:#B45309; padding:2px 7px; border-radius:10px; font-size:10px; font-weight:800; margin-left:8px;'>{asym:.1f}% Asym ({dom} &gt;)</span>"
            return f"<span style='background:#DCFCE7; color:#15803D; padding:2px 7px; border-radius:10px; font-size:10px; font-weight:700; margin-left:8px;'>{asym:.1f}% Sym</span>"

    # --- 4. SAFE DATA LOADING & MERGING ---
    @st.cache_data(ttl=300)
    def load_all_data():
        def safe_read_csv(secret_key):
            if secret_key in st.secrets and str(st.secrets[secret_key]).strip():
                try:
                    df = pd.read_csv(st.secrets[secret_key])
                    df.columns = df.columns.str.strip()
                    if 'Date' in df.columns:
                        df['Date'] = df['Date'].astype(str).str.strip().str.split(' ').str[0]
                        parsed_dates = pd.to_datetime(df['Date'], format='%m/%d/%Y', errors='coerce')
                        df['Date'] = parsed_dates.fillna(pd.to_datetime(df['Date'], errors='coerce'))
                    return df
                except Exception:
                    return pd.DataFrame()
            return pd.DataFrame()

        ash_df = safe_read_csv("ASH_URL")
        cmj_df = safe_read_csv("CMJ_URL")
        er_df = safe_read_csv("ER_URL")
        grip_df = safe_read_csv("GRIP_URL")
        sprint_df = safe_read_csv("SPRINT_20M_URL")
        roster_df = safe_read_csv("ROSTER_URL")
        swing_df = safe_read_csv("SWING_URL")
        throw_df = safe_read_csv("THROW_URL")
        practice_df = safe_read_csv("PRACTICE_URL")

        for df in [ash_df, cmj_df, er_df, grip_df, sprint_df, roster_df, swing_df, throw_df, practice_df]:
            if not df.empty:
                if 'Name' in df.columns and 'Player Name' not in df.columns:
                    df.rename(columns={'Name': 'Player Name'}, inplace=True)
                if 'Player Name' in df.columns:
                    df['Player Name'] = df['Player Name'].astype(str).str.strip()

        # Group Swings
        if not swing_df.empty:
            swing_sum_cols = [
                'Sum Swing Max Player Load', 'Swing Count',
                'Swing Max Rotation Band 1 Count', 'Swing Max Rotation Band 2 Count', 'Swing Max Rotation Band 3 Count',
                'Swing Max PL Band 1 Count', 'Swing Max PL Band 2 Count', 'Swing Max PL Band 3 Count'
            ]
            swing_med_cols = [
                'Swing Max Player Load Fwd % (median)', 'Swing Max Player Load Side % (median)', 'Swing Max Player Load Up % (median)'
            ]
            for col in swing_sum_cols + swing_med_cols:
                if col in swing_df.columns:
                    swing_df[col] = clean_num_series(swing_df[col])

            agg_dict = {c: 'sum' for c in swing_sum_cols if c in swing_df.columns}
            for c in swing_med_cols:
                if c in swing_df.columns:
                    agg_dict[c] = 'median'
            if 'Session Type' in swing_df.columns:
                agg_dict['Session Type'] = lambda x: ', '.join(x.dropna().unique())
            if 'Activity' in swing_df.columns:
                agg_dict['Activity'] = lambda x: ', '.join(x.dropna().unique())
            
            swing_df = swing_df.groupby(['Player Name', 'Date'], as_index=False).agg(agg_dict)

        # Group Throws
        if not throw_df.empty:
            throw_cols = [
                'Total Throw Count', 'Total Throw Player Load',
                'Total Throw Count - Player Load 1', 'Total Throw Count - Player Load 2', 'Total Throw Count - Player Load 3',
                'Total Throw Count - Rotation Band 1', 'Total Throw Count - Rotation Band 2', 'Total Throw Count - Rotation Band 3'
            ]
            for col in throw_cols:
                if col in throw_df.columns:
                    throw_df[col] = clean_num_series(throw_df[col])

            agg_dict_t = {c: 'sum' for c in throw_cols if c in throw_df.columns}
            if 'Session Type' in throw_df.columns:
                agg_dict_t['Session Type'] = lambda x: ', '.join(x.dropna().unique())
            if 'Activity' in throw_df.columns:
                agg_dict_t['Activity'] = lambda x: ', '.join(x.dropna().unique())

            throw_df = throw_df.groupby(['Player Name', 'Date'], as_index=False).agg(agg_dict_t)

        # Clean Practice Data
        if not practice_df.empty:
            pract_cols = [
                'Total Player Load', 'Total Distance (y)', 'Total Distance 80-100% Velocity (y)',
                'Total Distance 90-100% Velocity (y)', 'Maximum Velocity (mph)',
                'IMA Accel High', 'IMA Accel Medium', 'IMA Accel Low',
                'IMA CoD Left High', 'IMA CoD Left Medium', 'IMA CoD Left Low',
                'IMA CoD Right High', 'IMA CoD Right Medium', 'IMA CoD Right Low',
                'IMA Decel High', 'IMA Decel Medium', 'IMA Decel Low'
            ]
            for col in pract_cols:
                if col in practice_df.columns:
                    practice_df[col] = clean_num_series(practice_df[col])

        # Map Photos
        photo_dict = {}
        if not roster_df.empty:
            photo_col_candidates = [c for c in roster_df.columns if any(k in c.lower() for k in ['photo', 'picture', 'headshot', 'image', 'url'])]
            p_col = photo_col_candidates[0] if photo_col_candidates else None
            name_col = 'Player Name' if 'Player Name' in roster_df.columns else roster_df.columns[0]
            if p_col:
                for _, r in roster_df.iterrows():
                    val = str(r[p_col]).strip()
                    if val and val.lower() != 'nan':
                        photo_dict[str(r[name_col]).strip().lower()] = val

        # Clean Assessments
        for df, col_keywords in [
            (ash_df, ['force', 'asym', 'rfd']),
            (cmj_df, ['height', 'power', 'rsi', 'velocity', 'force', 'impulse', 'rfd', 'stiffness', 'bw']),
            (er_df, ['rom', 'asymmetry', 'asym', 'max']),
            (grip_df, ['force', 'asymmetry', 'asym']),
            (sprint_df, ['time', '20m', '20y', '20yd', 'sec', 'speed'])
        ]:
            if not df.empty:
                for col in df.columns:
                    if any(k in col.lower() for k in col_keywords):
                        df[col] = clean_num_series(df[col])

        return ash_df, cmj_df, er_df, grip_df, sprint_df, swing_df, throw_df, practice_df, photo_dict

    ash_df, cmj_df, er_df, grip_df, sprint_df, swing_df, throw_df, practice_df, photo_dict = load_all_data()

    def find_col(df, options):
        if df.empty:
            return None
        for opt in options:
            match = [c for c in df.columns if c.strip().lower() == opt.strip().lower()]
            if match:
                return match[0]
            match_part = [c for c in df.columns if opt.strip().lower() in c.strip().lower()]
            if match_part:
                return match_part[0]
        return None

    # --- 5. SEASON & CALENDAR DATE RANGE SETUP ---
    all_athletes = sorted(list(set(
        list(ash_df['Player Name'].dropna().unique() if 'Player Name' in ash_df.columns else []) +
        list(cmj_df['Player Name'].dropna().unique() if 'Player Name' in cmj_df.columns else []) +
        list(er_df['Player Name'].dropna().unique() if 'Player Name' in er_df.columns else []) +
        list(grip_df['Player Name'].dropna().unique() if 'Player Name' in grip_df.columns else []) +
        list(sprint_df['Player Name'].dropna().unique() if 'Player Name' in sprint_df.columns else []) +
        list(swing_df['Player Name'].dropna().unique() if 'Player Name' in swing_df.columns else []) +
        list(throw_df['Player Name'].dropna().unique() if 'Player Name' in throw_df.columns else []) +
        list(practice_df['Player Name'].dropna().unique() if 'Player Name' in practice_df.columns else [])
    )))

    if all_athletes:
        today = date.today()

        # --- MASTER VIEW TOGGLE ---
        st.markdown("""
            <style>
            div[data-testid="stRadio"] > div {
                background-color: #F8F9FA;
                padding: 10px 15px;
                border-radius: 8px;
                border: 1px solid #EAEAEA;
                display: inline-flex;
            }
            </style>
        """, unsafe_allow_html=True)
        
        view_mode = st.radio(
            "Select Dashboard View:", 
            ["Team Overview", "Individual Athlete"], 
            horizontal=True,
            label_visibility="collapsed"
        )
        st.markdown("<br class='no-print'>", unsafe_allow_html=True)

        # --- GLOBAL FILTERS ---
        f_col1, f_col2, f_col3, f_col4, f_col5, f_col6 = st.columns([1.2, 1, 1, 1, 0.5, 0.6])
        
        with f_col1:
            if view_mode == "Individual Athlete":
                selected = st.selectbox("Select Athlete", all_athletes, key="global_athlete_select")
            else:
                selected = None
                st.markdown("""
                    <div class='no-print' style='padding: 8px 12px; background-color: rgba(255, 130, 0, 0.1); border-left: 4px solid #FF8200; border-radius: 4px; color: #1D1D1F; font-weight: 700; font-size: 14px;'>
                        Viewing Full Team Roster
                    </div>
                """, unsafe_allow_html=True)
            
        with f_col2:
            season_option = st.selectbox(
                "Season Preset", 
                ["Fall 2026 (Current)", "Spring 2026", "All Time", "Custom Range"], 
                index=0,
                key="global_season_select"
            )

        if "last_season_option" not in st.session_state:
            st.session_state["last_season_option"] = season_option

        if season_option != st.session_state["last_season_option"]:
            st.session_state["last_season_option"] = season_option
            if season_option == "Spring 2026":
                st.session_state["global_start_date"] = date(2026, 1, 1)
                st.session_state["global_end_date"] = date(2026, 5, 31)
            elif season_option == "Fall 2026 (Current)":
                st.session_state["global_start_date"] = date(2026, 8, 21)
                st.session_state["global_end_date"] = today
            elif season_option == "All Time":
                st.session_state["global_start_date"] = date(2020, 1, 1)
                st.session_state["global_end_date"] = today

        if "global_start_date" not in st.session_state:
            st.session_state["global_start_date"] = date(2026, 8, 21)
        if "global_end_date" not in st.session_state:
            st.session_state["global_end_date"] = today

        with f_col3:
            start_date_val = st.date_input("Start Date", key="global_start_date")

        with f_col4:
            end_date_val = st.date_input("End Date", key="global_end_date")

        with f_col5:
            st.markdown("<div class='no-print' style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("Refresh"):
                st.cache_data.clear()
                st.rerun()

        with f_col6:
            st.markdown("<div class='no-print' style='height: 28px;'></div>", unsafe_allow_html=True)
            components.html(
                """
                <button onclick="window.parent.print()" style="
                    background-color: #FFFFFF; 
                    border: 1px solid #E2E8F0; 
                    border-radius: 8px; 
                    color: #1D1D1F; 
                    cursor: pointer; 
                    font-size: 14px; 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    padding: 0; 
                    width: 100%; 
                    height: 38px;
                    box-shadow: 0 1px 2px rgba(0,0,0,0.04);
                    font-weight: 600;">
                    Print View
                </button>
                """,
                height=45
            )
        start_dt = pd.to_datetime(start_date_val)
        end_dt = pd.to_datetime(end_date_val) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

        def filter_season(df):
            if df.empty or 'Date' not in df.columns:
                return df
            return df[(df['Date'] >= start_dt) & (df['Date'] <= end_dt)]

        ash_l_col = find_col(ash_df, ['Peak Vertical Force [N] (L)', 'Force (L)', 'Peak Force (L)'])
        ash_r_col = find_col(ash_df, ['Peak Vertical Force [N] (R)', 'Force (R)', 'Peak Force (R)'])
        cmj_h_col = find_col(cmj_df, ['Jump Height (Imp-Mom) [cm]', 'Jump Height [cm]', 'Jump Height (cm)'])
        cmj_rsi_col = find_col(cmj_df, ['RSI-modified (Imp-Mom) [m/s]', 'RSI-modified', 'RSI-m'])
        er_l_col = find_col(er_df, ['L Max ROM (°)', 'L Max ROM', 'Left Max ROM', 'L ROM'])
        er_r_col = find_col(er_df, ['R Max ROM (°)', 'R Max ROM', 'Right Max ROM', 'R ROM'])
        grip_l_col = find_col(grip_df, ['L Max Force (N)', 'L Max Force', 'Left Max Force (N)', 'Force (L)', 'L Grip'])
        grip_r_col = find_col(grip_df, ['R Max Force (N)', 'R Max Force', 'Right Max Force (N)', 'Force (R)', 'R Grip'])
        sprint_time_col = find_col(sprint_df, ['Time', '20m Time', '20m Sprint', '20yd Time', '20yd Sprint', 'Time (s)', '20m (s)', '20yd (s)', '20m', '20yd'])

        # Global Filtered DataFrames per Selected Athlete (Only process if in Individual Mode)
        if selected:
            raw_ash = ash_df[ash_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in ash_df.columns else pd.DataFrame()
            raw_cmj = cmj_df[cmj_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in cmj_df.columns else pd.DataFrame()
            raw_er = er_df[er_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in er_df.columns else pd.DataFrame()
            raw_grip = grip_df[grip_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in grip_df.columns else pd.DataFrame()
            raw_sprint = sprint_df[sprint_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in sprint_df.columns else pd.DataFrame()
            raw_swing = swing_df[swing_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in swing_df.columns else pd.DataFrame()
            raw_throw = throw_df[throw_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in throw_df.columns else pd.DataFrame()
            raw_practice = practice_df[practice_df['Player Name'] == selected].sort_values('Date') if 'Player Name' in practice_df.columns else pd.DataFrame()

            p_ash = filter_season(raw_ash).copy()
            p_cmj = filter_season(raw_cmj).copy()
            p_er = filter_season(raw_er).copy()
            p_grip = filter_season(raw_grip).copy()
            p_sprint = filter_season(raw_sprint).copy()
            p_swing = filter_season(raw_swing).copy()
            p_throw = filter_season(raw_throw).copy()
            p_practice = filter_season(raw_practice).copy()

        def render_custom_table(df):
            if df.empty:
                return "<p style='font-size:12px; color:#6C757D; text-align:center;'>No records found for selected date range.</p>"
            html = '<div class="table-container"><table class="coach-table"><thead><tr>'
            for col in df.columns:
                html += f'<th>{col}</th>'
            html += '</tr></thead><tbody>'
            for _, row in df.iterrows():
                html += '<tr>'
                for val in row:
                    html += f'<td>{val}</td>'
                html += '</tr>'
            html += '</tbody></table></div>'
            return html

        # --- Assessment Cards Helper ---
        def render_assessment_cards():
            has_any_data = False

            # 1. ASH
            if not p_ash.empty and ash_l_col and ash_r_col:
                has_any_data = True
                last_ash = p_ash.iloc[-1]
                ash_date = pd.to_datetime(last_ash['Date']).strftime('%b %d, %Y')
                asym_html = get_asym_badge(last_ash[ash_l_col], last_ash[ash_r_col])
                st.markdown(f"""
                    <div class="assessment-card border-orange">
                        <div class="card-top">
                            <div class="card-title-wrap">
                                <span class="badge-num badge-orange">1</span>
                                <span class="card-title">ASH Isometric Shoulder Test</span>
                            </div>
                            <span class="card-date">{ash_date}</span>
                        </div>
                        <div class="card-metrics">
                            <strong>Left Peak Force:</strong> {last_ash[ash_l_col]:.1f} N &nbsp;|&nbsp; 
                            <strong>Right Peak Force:</strong> {last_ash[ash_r_col]:.1f} N {asym_html}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            # 2. CMJ
            if not p_cmj.empty and cmj_h_col:
                has_any_data = True
                last_cmj = p_cmj.iloc[-1]
                cmj_date = pd.to_datetime(last_cmj['Date']).strftime('%b %d, %Y')
                rsi_val = f" &nbsp;|&nbsp; <strong>RSI-m:</strong> {last_cmj[cmj_rsi_col]:.2f}" if cmj_rsi_col and not pd.isna(last_cmj[cmj_rsi_col]) else ""
                st.markdown(f"""
                    <div class="assessment-card border-blue">
                        <div class="card-top">
                            <div class="card-title-wrap">
                                <span class="badge-num badge-blue">2</span>
                                <span class="card-title">Countermovement Jump</span>
                            </div>
                            <span class="card-date">{cmj_date}</span>
                        </div>
                        <div class="card-metrics">
                            <strong>Jump Height:</strong> {last_cmj[cmj_h_col]:.1f} cm{rsi_val}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            # 3. Shoulder ER ROM
            if not p_er.empty and er_l_col and er_r_col:
                has_any_data = True
                last_er = p_er.iloc[-1]
                er_date = pd.to_datetime(last_er['Date']).strftime('%b %d, %Y')
                er_asym_html = get_asym_badge(last_er[er_l_col], last_er[er_r_col], is_degrees=True)
                st.markdown(f"""
                    <div class="assessment-card border-orange">
                        <div class="card-top">
                            <div class="card-title-wrap">
                                <span class="badge-num badge-orange">3</span>
                                <span class="card-title">External Rotation (ER) ROM</span>
                            </div>
                            <span class="card-date">{er_date}</span>
                        </div>
                        <div class="card-metrics">
                            <strong>Left Max ROM:</strong> {last_er[er_l_col]:.1f}° &nbsp;|&nbsp; 
                            <strong>Right Max ROM:</strong> {last_er[er_r_col]:.1f}° {er_asym_html}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            # 4. Grip Strength
            if not p_grip.empty and grip_l_col and grip_r_col:
                has_any_data = True
                last_grip = p_grip.iloc[-1]
                grip_date = pd.to_datetime(last_grip['Date']).strftime('%b %d, %Y')
                grip_asym_html = get_asym_badge(last_grip[grip_l_col], last_grip[grip_r_col])
                st.markdown(f"""
                    <div class="assessment-card border-blue">
                        <div class="card-top">
                            <div class="card-title-wrap">
                                <span class="badge-num badge-blue">4</span>
                                <span class="card-title">Grip Strength Test</span>
                            </div>
                            <span class="card-date">{grip_date}</span>
                        </div>
                        <div class="card-metrics">
                            <strong>Left Max Force:</strong> {last_grip[grip_l_col]:.1f} N &nbsp;|&nbsp; 
                            <strong>Right Max Force:</strong> {last_grip[grip_r_col]:.1f} N {grip_asym_html}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            # 5. 20m / 20yd Sprint
            if not p_sprint.empty and sprint_time_col:
                has_any_data = True
                last_sprint = p_sprint.iloc[-1]
                sprint_date = pd.to_datetime(last_sprint['Date']).strftime('%b %d, %Y')
                st.markdown(f"""
                    <div class="assessment-card border-orange">
                        <div class="card-top">
                            <div class="card-title-wrap">
                                <span class="badge-num badge-orange">5</span>
                                <span class="card-title">20 yd Sprint Performance</span>
                            </div>
                            <span class="card-date">{sprint_date}</span>
                        </div>
                        <div class="card-metrics">
                            <strong>Time:</strong> {last_sprint[sprint_time_col]:.2f} s
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            if not has_any_data:
                st.info(f"No testing assessment entries found for {selected} within the selected date window ({start_dt.strftime('%b %d, %Y')} – {end_dt.strftime('%b %d, %Y')}).")


        # --- 6. CONDITIONAL NAVIGATION TAB RENDERING ---
        
        if view_mode == "Team Overview":
            tab_team_summary, tab_throw_cards, tab_swing_cards, tab_practice_cards, tab_report, tab_team_tests, tab_progression_tests = st.tabs([
                "TEAM SUMMARY", 
                "PLAYER THROW CARDS", 
                "PLAYER SWING CARDS", 
                "PRACTICE CARDS", 
                "VOLUME REPORT", 
                "TEAM TESTS",
                "PROGRESSION TESTING"
            ])

            # =========================================================================
            # TEAM SUMMARY (CATAPULT AGGREGATED ROSTER VIEW + WATCHLIST)
            # =========================================================================
            with tab_team_summary:
                st.markdown('<div class="section-header">Catapult Team Summary Overview</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                team_swing = filter_season(swing_df).copy() if not swing_df.empty else pd.DataFrame()
                team_throw = filter_season(throw_df).copy() if not throw_df.empty else pd.DataFrame()

                # --- COACH ACTION WATCHLIST BANNER (GROUPED COLUMNS) ---
                ash_alerts = []
                er_alerts = []
                throw_alerts = []

                if not ash_df.empty and ash_l_col and ash_r_col:
                    latest_ash = ash_df.dropna(subset=[ash_l_col, ash_r_col]).sort_values('Date').groupby('Player Name').last().reset_index()
                    for _, r in latest_ash.iterrows():
                        l_v, r_v = r[ash_l_col], r[ash_r_col]
                        if max(l_v, r_v) > 0:
                            asym = (abs(l_v - r_v) / max(l_v, r_v)) * 100
                            if asym >= 15.0:
                                weak_side = "L" if l_v < r_v else "R"
                                ash_alerts.append(
                                    f"<div style='display:flex; justify-content:space-between; align-items:center; padding:5px 0; border-bottom:1px solid #F1F5F9;'>"
                                    f"<span style='font-weight:700; color:#1D1D1F; font-size:12.5px;'>{r['Player Name']}</span>"
                                    f"<span style='background:#FEE2E2; color:#B91C1C; padding:2px 8px; border-radius:10px; font-size:11px; font-weight:800;'>{asym:.1f}% ({weak_side} &darr;)</span>"
                                    f"</div>"
                                )

                if not er_df.empty and er_l_col and er_r_col:
                    latest_er = er_df.dropna(subset=[er_l_col, er_r_col]).sort_values('Date').groupby('Player Name').last().reset_index()
                    for _, r in latest_er.iterrows():
                        diff_deg = abs(r[er_l_col] - r[er_r_col])
                        if diff_deg >= 10.0:
                            tight_side = "L" if r[er_l_col] < r[er_r_col] else "R"
                            er_alerts.append(
                                f"<div style='display:flex; justify-content:space-between; align-items:center; padding:5px 0; border-bottom:1px solid #F1F5F9;'>"
                                f"<span style='font-weight:700; color:#1D1D1F; font-size:12.5px;'>{r['Player Name']}</span>"
                                f"<span style='background:#FEF3C7; color:#B45309; padding:2px 8px; border-radius:10px; font-size:11px; font-weight:800;'>{diff_deg:.1f}° Gap ({tight_side})</span>"
                                f"</div>"
                            )

                if not team_throw.empty and 'Total Throw Count - Rotation Band 3' in team_throw.columns:
                    b3_leaders = team_throw.groupby('Player Name')['Total Throw Count - Rotation Band 3'].sum().sort_values(ascending=False)
                    for p_name, b3_val in b3_leaders.head(3).items():
                        if b3_val > 0:
                            throw_alerts.append(
                                f"<div style='display:flex; justify-content:space-between; align-items:center; padding:5px 0; border-bottom:1px solid #F1F5F9;'>"
                                f"<span style='font-weight:700; color:#1D1D1F; font-size:12.5px;'>{p_name}</span>"
                                f"<span style='background:#E0F2FE; color:#0369A1; padding:2px 8px; border-radius:10px; font-size:11px; font-weight:800;'>{int(b3_val)} Band 3</span>"
                                f"</div>"
                            )

                active_groups = []
                if ash_alerts:
                    active_groups.append(("ASH Force Asymmetry (&ge;15%)", "#EF4444", "".join(ash_alerts)))
                if er_alerts:
                    active_groups.append(("ER ROM Side Gap (&ge;10°)", "#F59E0B", "".join(er_alerts)))
                if throw_alerts:
                    active_groups.append(("High-Velo Throw Leaders", "#2F80ED", "".join(throw_alerts)))

                if active_groups:
                    st.markdown(
                        "<div style='font-size:11px; font-weight:800; color:#64748B; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:8px;'>Coach Action Watchlist &bull; Mechanical &amp; Workload Flags</div>",
                        unsafe_allow_html=True
                    )
                    w_cols = st.columns(len(active_groups), gap="medium")
                    for idx_g, (g_title, g_color, g_body) in enumerate(active_groups):
                        with w_cols[idx_g]:
                            st.markdown(f"""
                                <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid {g_color}; border-radius:10px; padding:12px 14px; margin-bottom:18px; box-shadow:0 1px 3px rgba(0,0,0,0.03); height:100%;">
                                    <div style="font-size:11.5px; font-weight:800; color:#0F172A; text-transform:uppercase; letter-spacing:0.4px; margin-bottom:8px;">{g_title}</div>
                                    {g_body}
                                </div>
                            """, unsafe_allow_html=True)

                if watchlist_alerts:
                    st.markdown(f"""
                        <div style="background: linear-gradient(90deg, #FFF7ED 0%, #FFFFFF 100%); border: 1px solid #FED7AA; border-left: 6px solid #FF8200; border-radius: 10px; padding: 12px 16px; margin-bottom: 18px;">
                            <div style="font-size: 11px; font-weight: 800; color: #C2410C; text-transform: uppercase; letter-spacing: 0.6px; margin-bottom: 6px;">Coach Action Watchlist &bull; Mechanical &amp; Workload Flags</div>
                            <div style="font-size: 12.5px; color: #1D1D1F; line-height: 1.6;">{" &nbsp;&bull;&nbsp; ".join(watchlist_alerts)}</div>
                        </div>
                    """, unsafe_allow_html=True)

                if team_swing.empty and team_throw.empty:
                    st.warning("No Catapult swing or throw data found for any athlete within the selected date range.")
                else:
                    swing_summary = pd.DataFrame()
                    if not team_swing.empty:
                        s_count_col = find_col(team_swing, ['Swing Count'])
                        s_load_col = find_col(team_swing, ['Sum Swing Max Player Load'])
                        s_b3_col = find_col(team_swing, ['Swing Max Rotation Band 3 Count'])

                        s_agg = {}
                        if s_count_col: s_agg[s_count_col] = 'sum'
                        if s_load_col: s_agg[s_load_col] = 'sum'
                        if s_b3_col: s_agg[s_b3_col] = 'sum'

                        if s_agg:
                            swing_summary = team_swing.groupby('Player Name', as_index=False).agg(s_agg)

                    throw_summary = pd.DataFrame()
                    if not team_throw.empty:
                        t_count_col = find_col(team_throw, ['Total Throw Count'])
                        t_load_col = find_col(team_throw, ['Total Throw Player Load'])
                        t_l3_col = find_col(team_throw, ['Total Throw Count - Player Load 3'])
                        t_b3_col = find_col(team_throw, ['Total Throw Count - Rotation Band 3'])

                        t_agg = {}
                        if t_count_col: t_agg[t_count_col] = 'sum'
                        if t_load_col: t_agg[t_load_col] = 'sum'
                        if t_l3_col: t_agg[t_l3_col] = 'sum'
                        if t_b3_col: t_agg[t_b3_col] = 'sum'

                        if t_agg:
                            throw_summary = team_throw.groupby('Player Name', as_index=False).agg(t_agg)

                    if not swing_summary.empty and not throw_summary.empty:
                        team_df = pd.merge(swing_summary, throw_summary, on='Player Name', how='outer')
                    elif not swing_summary.empty:
                        team_df = swing_summary
                    else:
                        team_df = throw_summary

                    team_df.fillna(0, inplace=True)

                    rename_dict = {}
                    if 'Swing Count' in team_df.columns: rename_dict['Swing Count'] = 'Total Swings'
                    if 'Sum Swing Max Player Load' in team_df.columns: rename_dict['Sum Swing Max Player Load'] = 'Swing Player Load'
                    if 'Swing Max Rotation Band 3 Count' in team_df.columns: rename_dict['Swing Max Rotation Band 3 Count'] = 'Band 3 Swings'
                    if 'Total Throw Count' in team_df.columns: rename_dict['Total Throw Count'] = 'Total Throws'
                    if 'Total Throw Player Load' in team_df.columns: rename_dict['Total Throw Player Load'] = 'Throw Player Load'
                    if 'Total Throw Count - Player Load 3' in team_df.columns: rename_dict['Total Throw Count - Player Load 3'] = 'Load 3 Throws'
                    if 'Total Throw Count - Rotation Band 3' in team_df.columns: rename_dict['Total Throw Count - Rotation Band 3'] = 'Band 3 Throws'

                    team_df.rename(columns=rename_dict, inplace=True)

                    col1, col2, col3, col4 = st.columns(4)
                    
                    tot_swings = int(team_df['Total Swings'].sum()) if 'Total Swings' in team_df.columns else 0
                    tot_throws = int(team_df['Total Throws'].sum()) if 'Total Throws' in team_df.columns else 0
                    active_players = len(team_df)
                    avg_swings = round(tot_swings / active_players, 1) if active_players > 0 else 0

                    with col1:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Active Athletes</h5>
                                <h3>{active_players}</h3>
                                <p>Logged Data</p>
                            </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Team Total Swings</h5>
                                <h3>{tot_swings:,}</h3>
                                <p>Accumulated Volume</p>
                            </div>
                        """, unsafe_allow_html=True)
                    with col3:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Team Total Throws</h5>
                                <h3>{tot_throws:,}</h3>
                                <p>Accumulated Volume</p>
                            </div>
                        """, unsafe_allow_html=True)
                    with col4:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Avg Swings / Player</h5>
                                <h3>{avg_swings}</h3>
                                <p>Team Mean</p>
                            </div>
                        """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sub-header-title">Athlete Workload Summary Table</div>', unsafe_allow_html=True)

                    numeric_cols = team_df.select_dtypes(include=[np.number]).columns
                    team_df[numeric_cols] = team_df[numeric_cols].round(1)

                    sort_col = 'Total Swings' if 'Total Swings' in team_df.columns else team_df.columns[1]
                    team_df.sort_values(by=sort_col, ascending=False, inplace=True)

                    def render_styled_team_table(df):
                        if df.empty:
                            return "<p style='text-align:center; color:#6C757D;'>No data available.</p>"
            
                        html = """
                        <style>
                            .styled-team-container { border: 1px solid #E2E8F0; border-radius: 10px; overflow-x: auto; margin-top: 10px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
                            .styled-team-table { width: 100%; border-collapse: collapse; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; text-align: center; }
                            .styled-team-table th { background-color: #F1F5F9; color: #1E293B; font-weight: 700; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; padding: 12px 10px; border-bottom: 2px solid #CBD5E1; text-align: center !important; }
                            .styled-team-table td { padding: 10px 12px; border-bottom: 1px solid #E2E8F0; font-size: 13px; color: #334155; text-align: center !important; }
                            .styled-team-table tbody tr:nth-child(even) { background-color: #F8FAFC; }
                            .styled-team-table tbody tr:hover { background-color: #EDF2F7; }
                            .col-swing { background-color: rgba(255, 130, 0, 0.03); }
                            .col-throw { background-color: rgba(47, 128, 237, 0.03); }
                        </style>
                        <div class="styled-team-container">
                            <table class="styled-team-table">
                                <thead>
                                    <tr>
                        """
            
                        for col in df.columns:
                            html += f'<th>{col}</th>'
                        html += '</tr></thead><tbody>'
            
                        for _, row in df.iterrows():
                            html += '<tr>'
                            for col_name, val in row.items():
                                cell_class = ""
                                if "Swing" in col_name:
                                    cell_class = 'class="col-swing"'
                                elif "Throw" in col_name:
                                    cell_class = 'class="col-throw"'
                    
                                formatted_val = f"{val:,}" if isinstance(val, (int, np.integer)) else f"{val}"
                                html += f'<td {cell_class}>{formatted_val}</td>'
                            html += '</tr>'
            
                        html += '</tbody></table></div>'
                        return html

                    st.markdown(render_styled_team_table(team_df), unsafe_allow_html=True)

                    csv = team_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="Download Team Summary CSV",
                        data=csv,
                        file_name=f"catapult_team_summary_{start_dt.strftime('%Y%m%d')}_{end_dt.strftime('%Y%m%d')}.csv",
                        mime='text/csv'
                    )


            # =========================================================================
            # PLAYER CARDS (DAILY THROW BREAKDOWN)
            # =========================================================================
            with tab_throw_cards:
                st.markdown('<div class="section-header">Player Throwing Cards</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                team_throw_cards = filter_season(throw_df).copy() if not throw_df.empty else pd.DataFrame()

                if team_throw_cards.empty:
                    st.info("No throw data available for the selected date range.")
                else:
                    players_with_throws = sorted(team_throw_cards['Player Name'].dropna().unique())
                    
                    t_count_col_global = find_col(team_throw_cards, ['Total Throw Count'])
                    if t_count_col_global:
                        player_totals = team_throw_cards.groupby('Player Name')[t_count_col_global].sum()
                        significant_threshold = player_totals.quantile(0.75) if len(player_totals) > 3 else 0
                    else:
                        significant_threshold = float('inf')
                    
                    cols = st.columns(3, gap="medium")

                    for idx, player in enumerate(players_with_throws):
                        player_data = team_throw_cards[team_throw_cards['Player Name'] == player].sort_values('Date')
                        if player_data.empty:
                            continue
                            
                        t_count_col = find_col(player_data, ['Total Throw Count'])
                        t_pl3_col = find_col(player_data, ['Total Throw Count - Player Load 3'])
                        t_rb3_col = find_col(player_data, ['Total Throw Count - Rotation Band 3'])
                        
                        sum_tot = player_data[t_count_col].sum() if t_count_col else 0
                        sum_pl3 = player_data[t_pl3_col].sum() if t_pl3_col else 0
                        sum_rb3 = player_data[t_rb3_col].sum() if t_rb3_col else 0
                        
                        max_day_throws = player_data[t_count_col].max() if t_count_col else 0
                        is_high_volume = (sum_tot >= significant_threshold) and (sum_tot > 0)
                        vol_badge = "<span style='background:#EF4444; color:white; font-size:9px; padding:2px 6px; border-radius:10px; margin-left:8px; vertical-align:middle; font-weight:800; letter-spacing:0.5px;'>HIGH VOLUME</span>" if is_high_volume else ""
                        
                        p_key = str(player).strip().lower()
                        photo_url = photo_dict.get(p_key, "https://via.placeholder.com/150/EAEAEA/6C757D?text=No+Photo")

                        act_col = find_col(player_data, ['Activity', 'Session Name'])

                        rows_html = ""
                        for _, row in player_data.iterrows():
                            if act_col and pd.notna(row[act_col]) and str(row[act_col]).strip() and str(row[act_col]).strip().lower() != 'nan':
                                activity_str = str(row[act_col]).strip()
                            else:
                                activity_str = row['Date'].strftime('%b %d') if pd.notna(row['Date']) else "N/A"
                                
                            raw_tot = row[t_count_col] if t_count_col and pd.notna(row[t_count_col]) else 0
                            tot = f"{raw_tot:.0f}"
                            pl3 = f"{row[t_pl3_col]:.0f}" if t_pl3_col and pd.notna(row[t_pl3_col]) else "0"
                            rb3 = f"{row[t_rb3_col]:.0f}" if t_rb3_col and pd.notna(row[t_rb3_col]) else "0"
                            
                            if raw_tot == max_day_throws and max_day_throws > 0:
                                bg_color = "rgba(255, 130, 0, 0.08)"
                                icon = " <span style='font-size: 9px; color: #FF8200; font-weight: 800; letter-spacing: 0.5px;'>MAX</span>"
                            else:
                                bg_color = "transparent"
                                icon = ""
                            
                            rows_html += f"<tr style='border-bottom: 1px solid #F1F5F9; background-color: {bg_color}; transition: background-color 0.15s ease;'><td style='padding: 10px 4px; text-align: left; font-weight: 600; color: #1D1D1F;'>{activity_str}</td><td style='padding: 10px 4px; color: #4895DB; font-weight: 800;'>{tot}{icon}</td><td style='padding: 10px 4px; color: #FF8200; font-weight: 600;'>{pl3}</td><td style='padding: 10px 4px; color: #FF8200; font-weight: 600;'>{rb3}</td></tr>"

                        footer_html = f"<tfoot style='position: sticky; bottom: 0; background: #F8FAFC; border-top: 2px solid #E2E8F0; z-index: 1;'><tr><td style='padding: 12px 4px; text-align: left; font-weight: 800; color: #1D1D1F; font-size: 11px; text-transform: uppercase;'>Total</td><td style='padding: 12px 4px; color: #4895DB; font-weight: 800;'>{sum_tot:,.0f}</td><td style='padding: 12px 4px; color: #FF8200; font-weight: 800;'>{sum_pl3:,.0f}</td><td style='padding: 12px 4px; color: #FF8200; font-weight: 800;'>{sum_rb3:,.0f}</td></tr></tfoot>"
                        
                        card_border = "#EF4444" if is_high_volume else "#FF8200"
                        
                        card_html = f"<div style='page-break-inside: avoid; break-inside: avoid; background: white; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); border: 1px solid #EAEAEA; border-top: 6px solid {card_border}; overflow: hidden; margin-bottom: 20px; height: 420px; display: flex; flex-direction: column;'><div style='background: linear-gradient(to right, #F8FAFC, #FFFFFF); padding: 18px 15px; display: flex; align-items: center; border-bottom: 1px solid #E2E8F0;'><img src='{photo_url}' style='width: 70px; height: 70px; box-sizing: border-box; padding: 6px; border-radius: 50%; object-fit: cover; border: 3px solid #4895DB; margin-right: 15px; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'><div><h3 style='margin: 0; color: #1D1D1F; font-size: 19px; font-weight: 800; letter-spacing: -0.3px;'>{player}</h3><p style='margin: 3px 0 0 0; color: #6C757D; font-size: 11px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.5px;'>Throwing Profile{vol_badge}</p></div></div><div style='padding: 0px 15px 0px 15px; flex-grow: 1; overflow-y: auto;'><table style='width: 100%; border-collapse: collapse; text-align: center; font-size: 13px; font-family: -apple-system, BlinkMacSystemFont, sans-serif;'><thead style='position: sticky; top: 0; background: white; z-index: 1;'><tr style='color: #475569; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.5px;'><th style='padding: 12px 4px; text-align: left; background: white; border-bottom: 2px solid #E2E8F0;'>Activity</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Total</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Band 3 PL</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Band 3 Rot</th></tr></thead><tbody>{rows_html}</tbody>{footer_html}</table></div></div>"
                        
                        with cols[idx % 3]:
                            st.markdown(card_html, unsafe_allow_html=True)

            # =========================================================================
            # PLAYER SWING CARDS (DAILY SWING BREAKDOWN)
            # =========================================================================
            with tab_swing_cards:
                st.markdown('<div class="section-header">Player Swing Cards</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                team_swing_cards = filter_season(swing_df).copy() if not swing_df.empty else pd.DataFrame()

                if team_swing_cards.empty:
                    st.info("No swing data available for the selected date range.")
                else:
                    players_with_swings = sorted(team_swing_cards['Player Name'].dropna().unique())
                    
                    s_count_col_global = find_col(team_swing_cards, ['Swing Count'])
                    if s_count_col_global:
                        player_totals_s = team_swing_cards.groupby('Player Name')[s_count_col_global].sum()
                        significant_threshold_s = player_totals_s.quantile(0.75) if len(player_totals_s) > 3 else 0
                    else:
                        significant_threshold_s = float('inf')
                    
                    s_cols = st.columns(3, gap="medium")

                    for idx, player in enumerate(players_with_swings):
                        player_data_s = team_swing_cards[team_swing_cards['Player Name'] == player].sort_values('Date')
                        if player_data_s.empty:
                            continue
                            
                        s_count_col = find_col(player_data_s, ['Swing Count'])
                        s_pl3_col = find_col(player_data_s, ['Swing Max PL Band 3 Count'])
                        s_rb3_col = find_col(player_data_s, ['Swing Max Rotation Band 3 Count'])
                        
                        sum_tot_s = player_data_s[s_count_col].sum() if s_count_col else 0
                        sum_pl3_s = player_data_s[s_pl3_col].sum() if s_pl3_col else 0
                        sum_rb3_s = player_data_s[s_rb3_col].sum() if s_rb3_col else 0
                        
                        max_day_swings = player_data_s[s_count_col].max() if s_count_col else 0
                        is_high_volume_s = (sum_tot_s >= significant_threshold_s) and (sum_tot_s > 0)
                        vol_badge_s = "<span style='background:#EF4444; color:white; font-size:9px; padding:2px 6px; border-radius:10px; margin-left:8px; vertical-align:middle; font-weight:800; letter-spacing:0.5px;'>HIGH VOLUME</span>" if is_high_volume_s else ""
                        
                        p_key_s = str(player).strip().lower()
                        photo_url_s = photo_dict.get(p_key_s, "https://via.placeholder.com/150/EAEAEA/6C757D?text=No+Photo")

                        act_col_s = find_col(player_data_s, ['Activity', 'Session Name'])

                        rows_html_s = ""
                        for _, row in player_data_s.iterrows():
                            if act_col_s and pd.notna(row[act_col_s]) and str(row[act_col_s]).strip() and str(row[act_col_s]).strip().lower() != 'nan':
                                activity_str_s = str(row[act_col_s]).strip()
                            else:
                                activity_str_s = row['Date'].strftime('%b %d') if pd.notna(row['Date']) else "N/A"
                                
                            raw_tot_s = row[s_count_col] if s_count_col and pd.notna(row[s_count_col]) else 0
                            tot_s = f"{raw_tot_s:.0f}"
                            pl3_s = f"{row[s_pl3_col]:.0f}" if s_pl3_col and pd.notna(row[s_pl3_col]) else "0"
                            rb3_s = f"{row[s_rb3_col]:.0f}" if s_rb3_col and pd.notna(row[s_rb3_col]) else "0"
                            
                            if raw_tot_s == max_day_swings and max_day_swings > 0:
                                bg_color_s = "rgba(47, 128, 237, 0.08)"
                                icon_s = " <span style='font-size: 9px; color: #2F80ED; font-weight: 800; letter-spacing: 0.5px;'>MAX</span>"
                            else:
                                bg_color_s = "transparent"
                                icon_s = ""
                            
                            rows_html_s += f"<tr style='border-bottom: 1px solid #F1F5F9; background-color: {bg_color_s}; transition: background-color 0.15s ease;'><td style='padding: 10px 4px; text-align: left; font-weight: 600; color: #1D1D1F;'>{activity_str_s}</td><td style='padding: 10px 4px; color: #4895DB; font-weight: 800;'>{tot_s}{icon_s}</td><td style='padding: 10px 4px; color: #FF8200; font-weight: 600;'>{pl3_s}</td><td style='padding: 10px 4px; color: #FF8200; font-weight: 600;'>{rb3_s}</td></tr>"

                        footer_html_s = f"<tfoot style='position: sticky; bottom: 0; background: #F8FAFC; border-top: 2px solid #E2E8F0; z-index: 1;'><tr><td style='padding: 12px 4px; text-align: left; font-weight: 800; color: #1D1D1F; font-size: 11px; text-transform: uppercase;'>Total</td><td style='padding: 12px 4px; color: #4895DB; font-weight: 800;'>{sum_tot_s:,.0f}</td><td style='padding: 12px 4px; color: #FF8200; font-weight: 800;'>{sum_pl3_s:,.0f}</td><td style='padding: 12px 4px; color: #FF8200; font-weight: 800;'>{sum_rb3_s:,.0f}</td></tr></tfoot>"
                        
                        card_border_s = "#EF4444" if is_high_volume_s else "#2F80ED"
                        
                        card_html_s = f"<div style='page-break-inside: avoid; break-inside: avoid; background: white; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); border: 1px solid #EAEAEA; border-top: 6px solid {card_border_s}; overflow: hidden; margin-bottom: 20px; height: 420px; display: flex; flex-direction: column;'><div style='background: linear-gradient(to right, #F8FAFC, #FFFFFF); padding: 18px 15px; display: flex; align-items: center; border-bottom: 1px solid #E2E8F0;'><img src='{photo_url_s}' style='width: 70px; height: 70px; box-sizing: border-box; padding: 6px; border-radius: 50%; object-fit: cover; border: 3px solid #4895DB; margin-right: 15px; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'><div><h3 style='margin: 0; color: #1D1D1F; font-size: 19px; font-weight: 800; letter-spacing: -0.3px;'>{player}</h3><p style='margin: 3px 0 0 0; color: #6C757D; font-size: 11px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.5px;'>Swing Profile{vol_badge_s}</p></div></div><div style='padding: 0px 15px 0px 15px; flex-grow: 1; overflow-y: auto;'><table style='width: 100%; border-collapse: collapse; text-align: center; font-size: 13px; font-family: -apple-system, BlinkMacSystemFont, sans-serif;'><thead style='position: sticky; top: 0; background: white; z-index: 1;'><tr style='color: #475569; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.5px;'><th style='padding: 12px 4px; text-align: left; background: white; border-bottom: 2px solid #E2E8F0;'>Activity</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Total</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Band 3 PL</th><th style='padding: 12px 4px; background: white; border-bottom: 2px solid #E2E8F0;'>Band 3 Rot</th></tr></thead><tbody>{rows_html_s}</tbody>{footer_html_s}</table></div></div>"
                        
                        with s_cols[idx % 3]:
                            st.markdown(card_html_s, unsafe_allow_html=True)
                            

            # =========================================================================
            # PRACTICE CARDS (TEAM-WIDE VIEW WITH VISUAL GRADE BARS)
            # =========================================================================
            with tab_practice_cards:
                st.markdown('<div class="section-header">Player Practice Score Cards</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                
                team_practice = filter_season(practice_df).copy() if not practice_df.empty else pd.DataFrame()
                team_s = filter_season(swing_df).copy() if not swing_df.empty else pd.DataFrame()
                team_t = filter_season(throw_df).copy() if not throw_df.empty else pd.DataFrame()

                if team_practice.empty:
                    st.info("No practice data available for the selected date range.")
                else:
                    if 'Activity' not in team_practice.columns:
                        team_practice['Activity'] = "Practice"
                        
                    temp_dates = team_practice.dropna(subset=['Date']).copy()
                    temp_dates['Session_Label'] = temp_dates['Date'].dt.strftime('%b %d, %Y') + " | " + temp_dates['Activity'].astype(str)
                    
                    unique_sessions = temp_dates[['Date', 'Activity', 'Session_Label']].drop_duplicates().sort_values('Date', ascending=False)
                    
                    if unique_sessions.empty:
                        st.warning("No valid dates found in practice data.")
                    else:
                        selected_session_label = st.selectbox("Select Practice Session:", unique_sessions['Session_Label'].tolist())
                        sel_date = unique_sessions[unique_sessions['Session_Label'] == selected_session_label].iloc[0]['Date']
                        
                        day_practice = team_practice[team_practice['Date'] == sel_date]
                        day_swing = team_s[team_s['Date'] == sel_date] if not team_s.empty else pd.DataFrame()
                        day_throw = team_t[team_t['Date'] == sel_date] if not team_t.empty else pd.DataFrame()
                        
                        players_with_practice = sorted(day_practice['Player Name'].dropna().unique())
                        
                        if not players_with_practice:
                            st.info("No player data for this specific session.")
                        else:
                            p_cols = st.columns(2, gap="large")
                            
                            for idx, player in enumerate(players_with_practice):
                                p_data = day_practice[day_practice['Player Name'] == player]
                                s_data = day_swing[day_swing['Player Name'] == player] if not day_swing.empty else pd.DataFrame()
                                t_data = day_throw[day_throw['Player Name'] == player] if not day_throw.empty else pd.DataFrame()
                                
                                date_30_days_ago = sel_date - pd.Timedelta(days=30)
                                
                                hist_p = practice_df[(practice_df['Player Name'] == player) & (practice_df['Date'] <= sel_date) & (practice_df['Date'] >= date_30_days_ago)]
                                hist_s = swing_df[(swing_df['Player Name'] == player) & (swing_df['Date'] <= sel_date) & (swing_df['Date'] >= date_30_days_ago)] if not swing_df.empty else pd.DataFrame()
                                hist_t = throw_df[(throw_df['Player Name'] == player) & (throw_df['Date'] <= sel_date) & (throw_df['Date'] >= date_30_days_ago)] if not throw_df.empty else pd.DataFrame()
                                
                                def get_30d_max(df, cols):
                                    if df.empty: return 1 
                                    valid_cols = [c for c in cols if c in df.columns]
                                    if not valid_cols: return 1
                                    daily_totals = df.groupby('Date')[valid_cols].sum().sum(axis=1)
                                    max_val = daily_totals.max()
                                    return max_val if max_val > 0 else 1

                                def get_daily_series(df, cols):
                                    if df.empty: return pd.Series(dtype=float)
                                    valid_cols = [c for c in cols if c in df.columns]
                                    if not valid_cols: return pd.Series(dtype=float)
                                    return df.groupby('Date')[valid_cols].sum().sum(axis=1)

                                def get_today_sum(df, cols):
                                    valid_cols = [c for c in cols if c in df.columns]
                                    return df[valid_cols].sum().sum() if valid_cols else 0

                                today_pl = get_today_sum(p_data, ['Total Player Load']) + get_today_sum(s_data, ['Sum Swing Max Player Load']) + get_today_sum(t_data, ['Total Throw Player Load'])
                                
                                p_series = get_daily_series(hist_p, ['Total Player Load'])
                                s_series = get_daily_series(hist_s, ['Sum Swing Max Player Load'])
                                t_series = get_daily_series(hist_t, ['Total Throw Player Load'])
                                combined_pl_series = pd.concat([p_series, s_series, t_series], axis=1).sum(axis=1)
                                max_pl = combined_pl_series.max() if not combined_pl_series.empty and combined_pl_series.max() > 0 else 1

                                metrics = [
                                    {"name": "Player Load", "today": today_pl, "max": max_pl},
                                    {"name": "Total Throws", "today": get_today_sum(t_data, ['Total Throw Count']), "max": get_30d_max(hist_t, ['Total Throw Count'])},
                                    {"name": "Total Swings", "today": get_today_sum(s_data, ['Swing Count']), "max": get_30d_max(hist_s, ['Swing Count'])},
                                    {"name": "Distance (y)", "today": get_today_sum(p_data, ['Total Distance (y)']), "max": get_30d_max(hist_p, ['Total Distance (y)'])},
                                    {"name": "IMA Accel", "today": get_today_sum(p_data, ['IMA Accel High', 'IMA Accel Medium', 'IMA Accel Low']), "max": get_30d_max(hist_p, ['IMA Accel High', 'IMA Accel Medium', 'IMA Accel Low'])},
                                    {"name": "IMA Decel", "today": get_today_sum(p_data, ['IMA Decel High', 'IMA Decel Medium', 'IMA Decel Low']), "max": get_30d_max(hist_p, ['IMA Decel High', 'IMA Decel Medium', 'IMA Decel Low'])},
                                    {"name": "IMA CoD L", "today": get_today_sum(p_data, ['IMA CoD Left High', 'IMA CoD Left Medium', 'IMA CoD Left Low']), "max": get_30d_max(hist_p, ['IMA CoD Left High', 'IMA CoD Left Medium', 'IMA CoD Left Low'])},
                                    {"name": "IMA CoD R", "today": get_today_sum(p_data, ['IMA CoD Right High', 'IMA CoD Right Medium', 'IMA CoD Right Low']), "max": get_30d_max(hist_p, ['IMA CoD Right High', 'IMA CoD Right Medium', 'IMA CoD Right Low'])},
                                ]

                                rows_html = ""
                                total_grade = 0
                                
                                for i, m in enumerate(metrics):
                                    grade = min(100, int(round((m['today'] / m['max']) * 100))) if m['today'] > 0 else 0
                                    total_grade += grade
                                    bg_color = "#FFFFFF" if i % 2 == 0 else "#FAFAFA"
                                    val_str = f"{m['today']:.1f}" if "PL" in m['name'] or "Distance" in m['name'] or "Player Load" in m['name'] else f"{int(m['today'])}"
                                    max_str = f"{m['max']:.1f}" if "PL" in m['name'] or "Distance" in m['name'] or "Player Load" in m['name'] else f"{int(m['max'])}"
                                    
                                    bar_color = "#10B981" if grade >= 85 else ("#2F80ED" if grade >= 65 else "#F59E0B")
                                    grade_cell = f"""
                                        <div style="display:flex; align-items:center; justify-content:center; gap:6px;">
                                            <span style="min-width:24px; text-align:right; font-weight:700;">{grade}</span>
                                            <div style="width:42px; height:6px; background:#E2E8F0; border-radius:3px; overflow:hidden;">
                                                <div style="width:{grade}%; height:100%; background:{bar_color};"></div>
                                            </div>
                                        </div>
                                    """
                                    rows_html += f"<tr style='background-color: {bg_color}; border-bottom: 1px solid #F1F5F9;'><td style='padding: 8px 12px; text-align: left; font-size: 13px; color: #1D1D1F;'>{m['name']}</td><td style='padding: 8px 12px; font-weight: 800; font-size: 13px; background-color: rgba(255, 130, 0, 0.15);'>{val_str}</td><td style='padding: 8px 12px; color: #475569; font-size: 13px;'>{max_str}</td><td style='padding: 8px 12px; color: #1D1D1F; font-size: 13px;'>{grade_cell}</td></tr>"
                                
                                session_score = int(round(total_grade / len(metrics)))
                                score_bg = "#15803D" if session_score >= 80 else ("#2F80ED" if session_score >= 60 else "#D97706")
                                
                                p_key = str(player).strip().lower()
                                photo_url = photo_dict.get(p_key, "https://via.placeholder.com/150/EAEAEA/6C757D?text=No+Photo")
                                
                                pract_card_html = f"<div style='background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); border: 1px solid #EAEAEA; overflow: hidden; margin-bottom: 20px; font-family: -apple-system, BlinkMacSystemFont, sans-serif;'><div style='background: #F8FAFC; padding: 12px 16px; display: flex; align-items: center; border-bottom: 1px solid #E2E8F0;'><img src='{photo_url}' style='width: 40px; height: 40px; border-radius: 50%; object-fit: cover; border: 2px solid #2F80ED; margin-right: 12px; background: white;'><h3 style='margin: 0; color: #1D1D1F; font-size: 16px; font-weight: 800;'>{player}</h3></div><div style='display: flex; flex-direction: row; align-items: stretch;'><div style='flex: 7; border-right: 1px solid #E2E8F0;'><table style='width: 100%; border-collapse: collapse; text-align: center;'><thead><tr style='background-color: #4895DB; color: white;'><th style='padding: 10px 12px; text-align: left; font-size: 11px; font-weight: 800; text-transform: uppercase;'>Metric</th><th style='padding: 10px 12px; font-size: 11px; font-weight: 800; text-transform: uppercase;'>Today Total</th><th style='padding: 10px 12px; font-size: 11px; font-weight: 800; text-transform: uppercase;'>30D Max</th><th style='padding: 10px 12px; font-size: 11px; font-weight: 800; text-transform: uppercase;'>Grade</th></tr><tr style='height: 3px; background-color: #FF8200;'><td colspan='4' style='padding:0;'></td></tr></thead><tbody>{rows_html}</tbody></table></div><div style='flex: 3; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 20px; background-color: #FFFFFF;'><div style='background-color: {score_bg}; color: white; border-radius: 12px; width: 100px; height: 75px; display: flex; justify-content: center; align-items: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'><span style='font-size: 38px; font-weight: 900; line-height: 1;'>{session_score}</span></div><div style='margin-top: 12px; font-size: 12px; font-weight: 900; color: #6C757D; text-transform: uppercase; letter-spacing: 0.5px;'>Session Score</div></div></div></div>"
                                
                                with p_cols[idx % 2]:
                                    st.markdown(pract_card_html, unsafe_allow_html=True)

            # =========================================================================
            # REPORT PAGE (SWINGS VS THROWS + COMBINED OVERLAY)
            # =========================================================================
            with tab_report:
                st.markdown('<div class="section-header">Activity Volume Report</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # Combined Dual-Axis Overlay Chart
                if not team_swing.empty and not team_throw.empty and 'Swing Count' in team_swing.columns and 'Total Throw Count' in team_throw.columns:
                    daily_s = team_swing.groupby('Date', as_index=False)['Swing Count'].sum()
                    daily_t = team_throw.groupby('Date', as_index=False)['Total Throw Count'].sum()
                    combo_df = pd.merge(daily_s, daily_t, on='Date', how='outer').fillna(0).sort_values('Date')

                    fig_combo = go.Figure()
                    fig_combo.add_trace(go.Bar(
                        x=combo_df['Date'], y=combo_df['Swing Count'],
                        name='Total Team Swings', marker_color='rgba(255, 130, 0, 0.75)'
                    ))
                    fig_combo.add_trace(go.Scatter(
                        x=combo_df['Date'], y=combo_df['Total Throw Count'],
                        name='Total Team Throws', mode='lines+markers',
                        line=dict(color='#2F80ED', width=3), marker=dict(size=7),
                        yaxis='y2'
                    ))
                    fig_combo.update_layout(
                        title=dict(text="Combined Daily Team Volume: Swings vs. Throws", font=dict(size=14, color='#1D1D1F')),
                        xaxis=dict(tickformat='%b %d, %Y'),
                        yaxis=dict(title="Total Swings", showgrid=True, gridcolor='#F1F5F9'),
                        yaxis2=dict(title="Total Throws", overlaying='y', side='right', showgrid=False),
                        height=310,
                        margin=dict(l=10, r=10, t=40, b=10),
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                    )
                    st.plotly_chart(fig_combo, use_container_width=True)
                    st.markdown("<br>", unsafe_allow_html=True)

                report_type = st.radio("Select Metric to View:", ["Swings", "Throws"], horizontal=True)
                st.markdown("<br>", unsafe_allow_html=True)

                if report_type == "Throws":
                    with st.expander("Throwing Metric Descriptions", expanded=False):
                        t_l1, t_l2, t_l3 = st.columns(3)
                        with t_l1:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Player Load 1</div>
                                    <div class="legend-desc">Light, low-effort throws. Examples include short-distance warming up, playing light catch, or casual sub-maximal returns.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 1</div>
                                    <div class="legend-desc">Throws made with minimal hip/torso separation or torso whip. These are typically flick throws, touch passes, or flat-footed tossing.</div>
                                </div>
                            """, unsafe_allow_html=True)
                        with t_l2:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Player Load 2</div>
                                    <div class="legend-desc">Moderate-effort throws. Examples include standard situational plays, standard infield/outfield drill throws, or medium-distance tracking.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 2</div>
                                    <div class="legend-desc">Standard mechanical throws where the body goes through a normal, controlled rotational sequence.</div>
                                </div>
                            """, unsafe_allow_html=True)
                        with t_l3:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Player Load 3</div>
                                    <div class="legend-desc">Max-effort, high-stress throws. Examples include high-velocity pitches, max-effort outfield crow-hops, or deep downfield quarterback passes.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 3</div>
                                    <div class="legend-desc">Highly explosive throws with aggressive trunk rotation and arm-whip. This tracks when an athlete is really letting the ball fly and using full rotational power.</div>
                                </div>
                            """, unsafe_allow_html=True)

                    if not team_throw.empty:
                        t_band_df = team_throw.groupby('Date', as_index=False).sum(numeric_only=True)
                        
                        fig_rep_throw_band = go.Figure()
                        if 'Total Throw Count - Player Load 1' in t_band_df.columns:
                            fig_rep_throw_band.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Player Load 1'], name='PL Band 1 (Low)', marker_color='#EC4899'))
                            fig_rep_throw_band.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Player Load 2'], name='PL Band 2 (Med)', marker_color='#3B82F6'))
                            fig_rep_throw_band.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Player Load 3'], name='PL Band 3 (High)', marker_color='#10B981'))

                        fig_rep_throw_band.update_layout(
                            barmode='stack',
                            title=dict(text="Team Throw Volume by Load Band", font=dict(size=14, color='#1D1D1F')),
                            xaxis=dict(title="", tickformat='%b %d, %Y', tickangle=-45),
                            yaxis_title="Throw Count",
                            height=350,
                            margin=dict(l=10, r=10, t=35, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11))
                        )
                        st.plotly_chart(fig_rep_throw_band, use_container_width=True)

                        st.markdown("<br>", unsafe_allow_html=True)

                        fig_rep_throw_rot = go.Figure()
                        if 'Total Throw Count - Rotation Band 1' in t_band_df.columns:
                            fig_rep_throw_rot.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Rotation Band 1'], name='Rot Band 1', marker_color='#EC4899'))
                            fig_rep_throw_rot.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Rotation Band 2'], name='Rot Band 2', marker_color='#3B82F6'))
                            fig_rep_throw_rot.add_trace(go.Bar(x=t_band_df['Date'], y=t_band_df['Total Throw Count - Rotation Band 3'], name='Rot Band 3', marker_color='#10B981'))

                        fig_rep_throw_rot.update_layout(
                            barmode='stack',
                            title=dict(text="Team Throw Volume by Rotation Velocity Band", font=dict(size=14, color='#1D1D1F')),
                            xaxis=dict(title="", tickformat='%b %d, %Y', tickangle=-45),
                            yaxis_title="Throw Count",
                            height=350,
                            margin=dict(l=10, r=10, t=35, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11))
                        )
                        st.plotly_chart(fig_rep_throw_rot, use_container_width=True)

                else:  # Swings selected
                    with st.expander("Batting Swing Metric Descriptions", expanded=False):
                        s_l1, s_l2, s_l3 = st.columns(3)
                        with s_l1:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 1</div>
                                    <div class="legend-desc">The total number of low-intensity/slower swings (e.g., check swings, warm-up swings).</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">PL Band 1</div>
                                    <div class="legend-desc">Swings with a low peak physical load/impact.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Forward % (Median)</div>
                                    <div class="legend-desc">What percentage of the peak swing load was directed strictly in the forward linear plane.</div>
                                </div>
                            """, unsafe_allow_html=True)
                        with s_l2:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 2</div>
                                    <div class="legend-desc">The total number of medium-intensity/moderate speed swings.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">PL Band 2</div>
                                    <div class="legend-desc">Swings with a medium peak physical load/impact.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Lateral % (Median)</div>
                                    <div class="legend-desc">The median percentage of peak swing force that was generated along the lateral (side-to-side) plane.</div>
                                </div>
                            """, unsafe_allow_html=True)
                        with s_l3:
                            st.markdown("""
                                <div class="legend-card">
                                    <div class="legend-title">Rotation Band 3</div>
                                    <div class="legend-desc">The total number of high-intensity/maximum speed swings.</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">PL Band 3</div>
                                    <div class="legend-desc">Swings with a high peak physical load/impact (fully aggressive cuts).</div>
                                </div>
                                <div class="legend-card">
                                    <div class="legend-title">Vertical % (Median)</div>
                                    <div class="legend-desc">The median percentage of peak swing force that was generated along the vertical (up-and-down) plane.</div>
                                </div>
                            """, unsafe_allow_html=True)

                    if not team_swing.empty:
                        s_band_df = team_swing.groupby('Date', as_index=False).sum(numeric_only=True)
                        fig_rep_swing_band = go.Figure()
                        if 'Swing Max Rotation Band 1 Count' in s_band_df.columns:
                            fig_rep_swing_band.add_trace(go.Bar(x=s_band_df['Date'], y=s_band_df['Swing Max Rotation Band 1 Count'], name='Band 1', marker_color='#F59E0B'))
                            fig_rep_swing_band.add_trace(go.Bar(x=s_band_df['Date'], y=s_band_df['Swing Max Rotation Band 2 Count'], name='Band 2', marker_color='#EF4444'))
                            fig_rep_swing_band.add_trace(go.Bar(x=s_band_df['Date'], y=s_band_df['Swing Max Rotation Band 3 Count'], name='Band 3', marker_color='#8B5CF6'))

                        fig_rep_swing_band.update_layout(
                            barmode='stack',
                            title=dict(text="Team Swing Volume by Rotation Velocity Band", font=dict(size=14, color='#1D1D1F')),
                            xaxis=dict(title="", tickformat='%b %d, %Y', tickangle=-45),
                            yaxis_title="Swing Count",
                            height=350,
                            margin=dict(l=10, r=10, t=35, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11))
                        )
                        st.plotly_chart(fig_rep_swing_band, use_container_width=True)

            # =========================================================================
            # TEAM TESTS (CMJ & ASH TRENDS)
            # =========================================================================
            with tab_team_tests:
                st.markdown('<div class="section-header">Team Assessment Trends</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                cmj_dates = cmj_df['Date'].dropna().dt.date.unique().tolist() if not cmj_df.empty and 'Date' in cmj_df.columns else []
                ash_dates = ash_df['Date'].dropna().dt.date.unique().tolist() if not ash_df.empty and 'Date' in ash_df.columns else []
                all_test_dates = sorted(list(set(cmj_dates + ash_dates)))

                if not all_test_dates:
                    st.info("No CMJ or ASH testing dates found in the dataset.")
                else:
                    default_curr_idx = len(all_test_dates) - 1
                    default_prev_idx = len(all_test_dates) - 2 if len(all_test_dates) > 1 else default_curr_idx

                    t_col1, t_col2, _ = st.columns([1, 1, 2])
                    with t_col1:
                        curr_date_sel = st.selectbox("Current Test Date:", all_test_dates, index=default_curr_idx, format_func=lambda x: x.strftime('%b %d, %Y'))
                    with t_col2:
                        prev_date_sel = st.selectbox("Previous Test Date:", all_test_dates, index=default_prev_idx, format_func=lambda x: x.strftime('%b %d, %Y'))
                        
                    st.markdown("<br>", unsafe_allow_html=True)

                    def get_test_trends_by_date(df, val_col, prev_date, curr_date, player_col='Player Name', date_col='Date'):
                        if df.empty or not val_col:
                            return pd.DataFrame()
                        
                        trends = []
                        temp = df.dropna(subset=[val_col]).copy()
                        temp['TempDate'] = temp[date_col].dt.date
                        
                        for player, grp in temp.groupby(player_col):
                            prev_record = grp[grp['TempDate'] == prev_date]
                            curr_record = grp[grp['TempDate'] == curr_date]
                            
                            prev_v = prev_record[val_col].mean() if not prev_record.empty else np.nan
                            curr_v = curr_record[val_col].mean() if not curr_record.empty else np.nan
                            
                            if pd.isna(prev_v) and pd.isna(curr_v):
                                continue
                                
                            trends.append({player_col: player, 'Prev': prev_v, 'Curr': curr_v})
                            
                        return pd.DataFrame(trends).set_index(player_col)

                    cmj_trends = get_test_trends_by_date(cmj_df, cmj_h_col, prev_date_sel, curr_date_sel)
                    ash_l_trends = get_test_trends_by_date(ash_df, ash_l_col, prev_date_sel, curr_date_sel)
                    ash_r_trends = get_test_trends_by_date(ash_df, ash_r_col, prev_date_sel, curr_date_sel)

                    team_test_df = pd.DataFrame(index=all_athletes)
                    team_test_df.index.name = 'Player Name'

                    if not cmj_trends.empty:
                        team_test_df = team_test_df.join(cmj_trends.rename(columns={'Prev': 'Prev CMJ', 'Curr': 'Curr CMJ'}))
                    if not ash_l_trends.empty:
                        team_test_df = team_test_df.join(ash_l_trends.rename(columns={'Prev': 'Prev ASH (L)', 'Curr': 'Curr ASH (L)'}))
                    if not ash_r_trends.empty:
                        team_test_df = team_test_df.join(ash_r_trends.rename(columns={'Prev': 'Prev ASH (R)', 'Curr': 'Curr ASH (R)'}))

                    team_test_df = team_test_df.dropna(how='all').reset_index()

                    def format_trend(prev_val, curr_val):
                        if pd.isna(curr_val):
                            return "-"
                        if pd.isna(prev_val):
                            return f"{curr_val:.1f}"
                        diff = curr_val - prev_val
                        
                        if diff > 0:
                            return f"{curr_val:.1f} <span style='color:#10B981; font-weight:bold;'>&uarr;</span>"
                        elif diff < 0:
                            return f"{curr_val:.1f} <span style='color:#EF4444; font-weight:bold;'>&darr;</span>"
                        else:
                            return f"{curr_val:.1f} <span style='color:#6C757D; font-weight:bold;'>-</span>"

                    if team_test_df.empty:
                        st.info("No CMJ or ASH testing data available for the selected dates.")
                    else:
                        html_table = """
                        <style>
                            .trend-table { width: 100%; border-collapse: collapse; text-align: center; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
                            .trend-table th { background-color: #F8FAFC; color: #475569; padding: 12px 10px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 2px solid #CBD5E1; text-align: center !important;}
                            .trend-table td { padding: 10px 12px; font-size: 13px; color: #334155; border-bottom: 1px solid #E2E8F0; text-align: center !important;}
                            .trend-table tbody tr:nth-child(even) { background-color: #F8FAFC; }
                            .trend-table tbody tr:hover { background-color: #EDF2F7; }
                            .col-cmj { background-color: rgba(47, 128, 237, 0.04); }
                            .col-ash { background-color: rgba(255, 130, 0, 0.04); }
                        </style>
                        <div class="styled-team-container">
                        <table class="trend-table">
                            <thead>
                                <tr>
                                    <th style="text-align: left !important;">Player Name</th>
                                    <th class="col-cmj">Prev CMJ (cm)</th>
                                    <th class="col-cmj">Current CMJ (cm)</th>
                                    <th class="col-ash">Prev ASH L (N)</th>
                                    <th class="col-ash">Current ASH L (N)</th>
                                    <th class="col-ash">Prev ASH R (N)</th>
                                    <th class="col-ash">Current ASH R (N)</th>
                                </tr>
                            </thead>
                            <tbody>
                        """
                        for _, row in team_test_df.iterrows():
                            p_name = row['Player Name']
                            p_cmj = f"{row['Prev CMJ']:.1f}" if pd.notna(row.get('Prev CMJ')) else "-"
                            c_cmj = format_trend(row.get('Prev CMJ'), row.get('Curr CMJ'))
                            p_ash_l = f"{row['Prev ASH (L)']:.1f}" if pd.notna(row.get('Prev ASH (L)')) else "-"
                            c_ash_l = format_trend(row.get('Prev ASH (L)'), row.get('Curr ASH (L)'))
                            p_ash_r = f"{row['Prev ASH (R)']:.1f}" if pd.notna(row.get('Prev ASH (R)')) else "-"
                            c_ash_r = format_trend(row.get('Prev ASH (R)'), row.get('Curr ASH (R)'))

                            html_table += "<tr>"
                            html_table += f"<td style='font-weight:600; text-align:left !important; color:#1D1D1F;'>{p_name}</td>"
                            html_table += f"<td class='col-cmj'>{p_cmj}</td>"
                            html_table += f"<td class='col-cmj'>{c_cmj}</td>"
                            html_table += f"<td class='col-ash'>{p_ash_l}</td>"
                            html_table += f"<td class='col-ash'>{c_ash_l}</td>"
                            html_table += f"<td class='col-ash'>{p_ash_r}</td>"
                            html_table += f"<td class='col-ash'>{c_ash_r}</td>"
                            html_table += "</tr>"

                        html_table += "</tbody></table></div>"
                        st.markdown(html_table, unsafe_allow_html=True)

            # =========================================================================
            # PROGRESSION TESTING (DATE MATRIX + FIRST-TO-LAST NET CHANGE SUMMARY)
            # =========================================================================
            with tab_progression_tests:
                st.markdown('<div class="section-header">Progression Testing Matrix (ER ROM, Grip & 20 yd Sprint)</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                season_er = filter_season(er_df).copy() if not er_df.empty else pd.DataFrame()
                season_grip = filter_season(grip_df).copy() if not grip_df.empty else pd.DataFrame()
                season_sprint = filter_season(sprint_df).copy() if not sprint_df.empty else pd.DataFrame()

                def get_metric_dates_and_lookup(df_src, val_col):
                    if df_src.empty or not val_col or val_col not in df_src.columns or 'Date' not in df_src.columns:
                        return [], {}
                    valid = df_src.dropna(subset=['Player Name', 'Date', val_col]).copy()
                    if valid.empty:
                        return [], {}
                    valid['TempDate'] = valid['Date'].dt.date
                    dates = sorted(valid['TempDate'].unique().tolist())
                    grouped = valid.groupby(['Player Name', 'TempDate'])[val_col].mean()
                    lookup = {(p, d): v for (p, d), v in grouped.items()}
                    return dates, lookup

                er_l_dates, er_l_map = get_metric_dates_and_lookup(season_er, er_l_col)
                er_r_dates, er_r_map = get_metric_dates_and_lookup(season_er, er_r_col)
                grip_l_dates, grip_l_map = get_metric_dates_and_lookup(season_grip, grip_l_col)
                grip_r_dates, grip_r_map = get_metric_dates_and_lookup(season_grip, grip_r_col)
                sprint_dates, sprint_map = get_metric_dates_and_lookup(season_sprint, sprint_time_col)

                metric_groups = [
                    {"title": "ER ROM Left (°)", "unit": "°", "dates": er_l_dates, "lookup": er_l_map, "fmt": "{:.1f}", "cls": "col-er", "lower_better": False},
                    {"title": "ER ROM Right (°)", "unit": "°", "dates": er_r_dates, "lookup": er_r_map, "fmt": "{:.1f}", "cls": "col-er", "lower_better": False},
                    {"title": "Grip Left (N)", "unit": " N", "dates": grip_l_dates, "lookup": grip_l_map, "fmt": "{:.1f}", "cls": "col-grip", "lower_better": False},
                    {"title": "Grip Right (N)", "unit": " N", "dates": grip_r_dates, "lookup": grip_r_map, "fmt": "{:.1f}", "cls": "col-grip", "lower_better": False},
                    {"title": "20 yd Sprint (s)", "unit": " s", "dates": sprint_dates, "lookup": sprint_map, "fmt": "{:.2f}", "cls": "col-sprint", "lower_better": True},
                ]
                metric_groups = [mg for mg in metric_groups if len(mg["dates"]) > 0]

                if not metric_groups:
                    st.info("No ER ROM, Grip Strength, or 20 yd Sprint records found for the selected date range.")
                else:
                    prog_players_all = sorted(list(set(
                        [k[0] for mg in metric_groups for k in mg["lookup"].keys()]
                    )))

                    selected_prog_players = st.multiselect(
                        "Filter Athletes (leave empty to show all tested athletes):",
                        options=prog_players_all,
                        default=[],
                        key="prog_athlete_filter"
                    )
                    display_players = selected_prog_players if selected_prog_players else prog_players_all

                    def format_prog_cell(curr_val, prev_val, fmt_str, lower_better=False):
                        if pd.isna(curr_val):
                            return "-"
                        val_str = fmt_str.format(curr_val)
                        if pd.isna(prev_val):
                            return val_str
                        diff = curr_val - prev_val
                        if abs(diff) < 1e-6:
                            return f"{val_str} <span style='color:#6C757D; font-weight:bold;'>-</span>"
                        improved = (diff < 0) if lower_better else (diff > 0)
                        arrow = "&uarr;" if diff > 0 else "&darr;"
                        color = "#10B981" if improved else "#EF4444"
                        return f"{val_str} <span style='color:{color}; font-weight:bold;'>{arrow}</span>"

                    def format_net_delta(first_val, last_val, fmt_str, unit_str, lower_better=False):
                        if pd.isna(first_val) or pd.isna(last_val):
                            return "-"
                        diff = last_val - first_val
                        if abs(diff) < 1e-6:
                            return f"<span style='color:#6C757D; font-weight:700;'>0.0{unit_str} -</span>"
                        improved = (diff < 0) if lower_better else (diff > 0)
                        arrow = "&uarr;" if diff > 0 else "&darr;"
                        sign = "+" if diff > 0 else ""
                        color = "#10B981" if improved else "#EF4444"
                        bg_pill = "rgba(16, 185, 129, 0.12)" if improved else "rgba(239, 68, 68, 0.12)"
                        diff_str = fmt_str.format(diff)
                        return (
                            f"<span style='background:{bg_pill}; color:{color}; padding:3px 8px; "
                            f"border-radius:6px; font-weight:800;'>{sign}{diff_str}{unit_str} {arrow}</span>"
                        )

                    # --- 1. TOP TABLE: FULL DATE-BY-DATE PROGRESSION MATRIX ---
                    prog_html = """
                    <style>
                        .prog-wrapper {
                            border: 1px solid #E2E8F0;
                            border-radius: 10px;
                            overflow-x: auto;
                            margin-top: 8px;
                            margin-bottom: 18px;
                            box-shadow: 0 2px 4px rgba(0,0,0,0.03);
                        }
                        .prog-table {
                            width: 100%;
                            border-collapse: collapse;
                            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                            text-align: center;
                            white-space: nowrap;
                        }
                        .prog-table th.metric-group-header {
                            background-color: #1E293B;
                            color: #FFFFFF;
                            font-size: 12px;
                            font-weight: 800;
                            text-transform: uppercase;
                            padding: 9px 12px;
                            border-left: 2px solid #475569;
                            letter-spacing: 0.5px;
                            text-align: center !important;
                        }
                        .prog-table th.sub-header {
                            background-color: #F1F5F9;
                            color: #334155;
                            font-size: 11px;
                            font-weight: 700;
                            padding: 8px 10px;
                            border-bottom: 2px solid #CBD5E1;
                            text-align: center !important;
                        }
                        .prog-table th.sticky-col, .prog-table td.sticky-col {
                            position: sticky;
                            left: 0;
                            z-index: 2;
                            text-align: left !important;
                            padding-left: 14px;
                            padding-right: 16px;
                            border-right: 2px solid #CBD5E1;
                        }
                        .prog-table th.sticky-col {
                            background-color: #0F172A;
                            color: #FFFFFF;
                            font-size: 12px;
                            font-weight: 800;
                            text-transform: uppercase;
                        }
                        .prog-table tbody tr:nth-child(odd) td.sticky-col {
                            background-color: #FFFFFF;
                        }
                        .prog-table tbody tr:nth-child(even) td.sticky-col {
                            background-color: #F8FAFC;
                        }
                        .prog-table tbody tr:hover td.sticky-col {
                            background-color: #EDF2F7;
                        }
                        .prog-table td {
                            padding: 9px 10px;
                            font-size: 13px;
                            color: #1E293B;
                            border-bottom: 1px solid #E2E8F0;
                            text-align: center !important;
                        }
                        .prog-table tbody tr:nth-child(even) {
                            background-color: #F8FAFC;
                        }
                        .prog-table tbody tr:hover {
                            background-color: #EDF2F7;
                        }
                        .group-start-border {
                            border-left: 2px solid #CBD5E1 !important;
                        }
                        .col-er { background-color: rgba(255, 130, 0, 0.04); }
                        .col-grip { background-color: rgba(47, 128, 237, 0.04); }
                        .col-sprint { background-color: rgba(16, 185, 129, 0.05); }
                    </style>
                    <div class="prog-wrapper">
                    <table class="prog-table">
                        <thead>
                            <tr>
                                <th class="sticky-col" rowspan="2">Player Name</th>
                    """

                    for mg in metric_groups:
                        prog_html += f'<th class="metric-group-header" colspan="{len(mg["dates"])}">{mg["title"]}</th>'

                    prog_html += "</tr><tr>"

                    for mg in metric_groups:
                        for idx_d, d_obj in enumerate(mg["dates"]):
                            border_cls = " group-start-border" if idx_d == 0 else ""
                            prog_html += f'<th class="sub-header{border_cls}">{d_obj.strftime("%b %d, %Y")}</th>'

                    prog_html += "</tr></thead><tbody>"

                    export_rows = []
                    for p_name in display_players:
                        prog_html += "<tr>"
                        prog_html += f'<td class="sticky-col" style="font-weight:700; color:#1D1D1F;">{p_name}</td>'
                        export_row = {"Player Name": p_name}

                        for mg in metric_groups:
                            prev_valid_val = np.nan
                            for idx_d, d_obj in enumerate(mg["dates"]):
                                curr_val = mg["lookup"].get((p_name, d_obj), np.nan)
                                border_cls = " group-start-border" if idx_d == 0 else ""
                                cell_html = format_prog_cell(curr_val, prev_valid_val, mg["fmt"], mg["lower_better"])
                                prog_html += f'<td class="{mg["cls"]}{border_cls}">{cell_html}</td>'

                                col_export_name = f"{mg['title']} ({d_obj.strftime('%b %d, %Y')})"
                                export_row[col_export_name] = round(float(curr_val), 2) if pd.notna(curr_val) else ""

                                if pd.notna(curr_val):
                                    prev_valid_val = curr_val

                        prog_html += "</tr>"
                        export_rows.append(export_row)

                    prog_html += "</tbody></table></div>"
                    st.markdown(prog_html, unsafe_allow_html=True)

                    if export_rows:
                        prog_export_df = pd.DataFrame(export_rows)
                        prog_csv = prog_export_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="Download Full Progression Matrix CSV",
                            data=prog_csv,
                            file_name=f"progression_matrix_{start_dt.strftime('%Y%m%d')}_{end_dt.strftime('%Y%m%d')}.csv",
                            mime='text/csv'
                        )

                    # --- 2. BOTTOM TABLE: FIRST-TO-LAST NET CHANGE SUMMARY ---
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="section-header">First-to-Last Net Change Summary</div>', unsafe_allow_html=True)
                    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                    delta_html = """
                    <div class="prog-wrapper">
                    <table class="prog-table">
                        <thead>
                            <tr>
                                <th class="sticky-col" rowspan="2">Player Name</th>
                    """

                    for mg in metric_groups:
                        delta_html += f'<th class="metric-group-header" colspan="3">{mg["title"]}</th>'

                    delta_html += "</tr><tr>"

                    for mg in metric_groups:
                        delta_html += '<th class="sub-header group-start-border">First</th>'
                        delta_html += '<th class="sub-header">Latest</th>'
                        delta_html += '<th class="sub-header">Net Change</th>'

                    delta_html += "</tr></thead><tbody>"

                    delta_export_rows = []
                    for p_name in display_players:
                        delta_html += "<tr>"
                        delta_html += f'<td class="sticky-col" style="font-weight:700; color:#1D1D1F;">{p_name}</td>'
                        delta_export_row = {"Player Name": p_name}

                        for mg in metric_groups:
                            valid_vals = [
                                mg["lookup"][(p_name, d_obj)]
                                for d_obj in mg["dates"]
                                if (p_name, d_obj) in mg["lookup"] and pd.notna(mg["lookup"][(p_name, d_obj)])
                            ]

                            first_val = valid_vals[0] if len(valid_vals) >= 1 else np.nan
                            last_val = valid_vals[-1] if len(valid_vals) >= 2 else np.nan

                            first_disp = mg["fmt"].format(first_val) if pd.notna(first_val) else "-"
                            last_disp = mg["fmt"].format(last_val) if pd.notna(last_val) else "-"
                            net_disp = format_net_delta(first_val, last_val, mg["fmt"], mg["unit"], mg["lower_better"])

                            delta_html += f'<td class="{mg["cls"]} group-start-border">{first_disp}</td>'
                            delta_html += f'<td class="{mg["cls"]}" style="font-weight:700;">{last_disp}</td>'
                            delta_html += f'<td class="{mg["cls"]}">{net_disp}</td>'

                            delta_export_row[f"{mg['title']} - First"] = round(float(first_val), 2) if pd.notna(first_val) else ""
                            delta_export_row[f"{mg['title']} - Latest"] = round(float(last_val), 2) if pd.notna(last_val) else ""
                            delta_export_row[f"{mg['title']} - Net Change"] = (
                                round(float(last_val - first_val), 2)
                                if (pd.notna(first_val) and pd.notna(last_val))
                                else ""
                            )

                        delta_html += "</tr>"
                        delta_export_rows.append(delta_export_row)

                    delta_html += "</tbody></table></div>"
                    st.markdown(delta_html, unsafe_allow_html=True)

                    if delta_export_rows:
                        delta_export_df = pd.DataFrame(delta_export_rows)
                        delta_csv = delta_export_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="Download First-to-Last Change Summary CSV",
                            data=delta_csv,
                            file_name=f"progression_net_change_{start_dt.strftime('%Y%m%d')}_{end_dt.strftime('%Y%m%d')}.csv",
                            mime='text/csv'
                        )

        # --- INDIVIDUAL ATHLETE VIEW ---
        elif view_mode == "Individual Athlete":
            # Render Active Athlete Header Banner
            p_photo = photo_dict.get(str(selected).strip().lower(), "https://via.placeholder.com/150/EAEAEA/6C757D?text=No+Photo")
            st.markdown(f"""
                <div class="athlete-banner">
                    <div class="athlete-info">
                        <img src="{p_photo}" class="player-photo">
                        <div>
                            <h2 class="athlete-name">{selected}</h2>
                            <p class="athlete-sub">SOFTBALL PERFORMANCE PROFILE &bull; {start_dt.strftime('%b %d, %Y')} – {end_dt.strftime('%b %d, %Y')}</p>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <span style="background: rgba(255,130,0,0.12); color: #FF8200; font-weight: 800; font-size: 11px; padding: 5px 12px; border-radius: 20px; text-transform: uppercase;">Active Athlete View</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            tab_catapult, tab_practice, tab_testing = st.tabs(["CATAPULT PROFILE", "PRACTICE SCORE CARD", "TESTING ASSESSMENTS"])

            # =========================================================================
            # CATAPULT PROFILE (SWING & THROW ANALYTICS + SWING VECTOR SPLIT)
            # =========================================================================
            with tab_catapult:
                st.markdown('<div class="section-header">Catapult Swing & Throw Analytics</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                with st.expander("Metric Descriptions", expanded=False):
                    st.markdown("#### **Throwing Metrics Legend**")
                    t_l1, t_l2, t_l3 = st.columns(3)
                    with t_l1:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Player Load 1</div>
                                <div class="legend-desc">Light, low-effort throws. Examples include short-distance warming up, playing light catch, or casual sub-maximal returns.</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 1</div>
                                <div class="legend-desc">Throws made with minimal hip/torso separation or torso whip. These are typically flick throws, touch passes, or flat-footed tossing.</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with t_l2:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Player Load 2</div>
                                <div class="legend-desc">Moderate-effort throws. Examples include standard situational plays, standard infield/outfield drill throws, or medium-distance tracking.</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 2</div>
                                <div class="legend-desc">Standard mechanical throws where the body goes through a normal, controlled rotational sequence.</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with t_l3:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Player Load 3</div>
                                <div class="legend-desc">Max-effort, high-stress throws. Examples include high-velocity pitches, max-effort outfield crow-hops, or deep downfield quarterback passes.</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 3</div>
                                <div class="legend-desc">Highly explosive throws with aggressive trunk rotation and arm-whip. This tracks when an athlete is really letting the ball fly and using full rotational power.</div>
                            </div>
                        """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("#### **Batting Swing Metrics Legend**")
                    s_l1, s_l2, s_l3 = st.columns(3)
                    with s_l1:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 1</div>
                                <div class="legend-desc">The total number of low-intensity/slower swings (e.g., check swings, warm-up swings).</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">PL Band 1</div>
                                <div class="legend-desc">Swings with a low peak physical load/impact.</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with s_l2:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 2</div>
                                <div class="legend-desc">The total number of medium-intensity/moderate speed swings.</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">PL Band 2</div>
                                <div class="legend-desc">Swings with a medium peak physical load/impact.</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with s_l3:
                        st.markdown("""
                            <div class="legend-card">
                                <div class="legend-title">Rotation Band 3</div>
                                <div class="legend-desc">The total number of high-intensity/maximum speed swings.</div>
                            </div>
                            <div class="legend-card">
                                <div class="legend-title">PL Band 3</div>
                                <div class="legend-desc">Swings with a high peak physical load/impact (fully aggressive cuts).</div>
                            </div>
                        """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                c_col1, c_col2 = st.columns(2, gap="large")

                with c_col1:
                    st.markdown('<div class="sub-header-title">Throwing Load Summary</div>', unsafe_allow_html=True)
                    if not p_throw.empty:
                        tot_throws = p_throw['Total Throw Count'].sum() if 'Total Throw Count' in p_throw.columns else 0
                        tot_throw_pl = p_throw['Total Throw Player Load'].sum() if 'Total Throw Player Load' in p_throw.columns else 0

                        kpi1, kpi2 = st.columns(2)
                        with kpi1:
                            st.markdown(f"""
                                <div class="catapult-card">
                                    <h5>Total Throws</h5>
                                    <h3>{int(tot_throws):,}</h3>
                                    <p>Selected Window</p>
                                </div>
                            """, unsafe_allow_html=True)
                        with kpi2:
                            st.markdown(f"""
                                <div class="catapult-card">
                                    <h5>Throw Player Load</h5>
                                    <h3>{tot_throw_pl:.1f}</h3>
                                    <p>Selected Window</p>
                                </div>
                            """, unsafe_allow_html=True)

                        fig_throw = go.Figure()
                        if 'Total Throw Count - Player Load 1' in p_throw.columns:
                            fig_throw.add_trace(go.Bar(x=p_throw['Date'], y=p_throw['Total Throw Count - Player Load 1'], name='PL Band 1 (Low)', marker_color='#EC4899'))
                            fig_throw.add_trace(go.Bar(x=p_throw['Date'], y=p_throw['Total Throw Count - Player Load 2'], name='PL Band 2 (Med)', marker_color='#3B82F6'))
                            fig_throw.add_trace(go.Bar(x=p_throw['Date'], y=p_throw['Total Throw Count - Player Load 3'], name='PL Band 3 (High)', marker_color='#10B981'))
                            
                        fig_throw.update_layout(
                            barmode='stack',
                            title=dict(text="Throw Volume by Load Band", font=dict(size=13, color='#1D1D1F')),
                            xaxis_title="",
                            yaxis_title="Throw Count",
                            height=290,
                            margin=dict(l=10, r=10, t=35, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10))
                        )
                        st.plotly_chart(fig_throw, use_container_width=True)

                        with st.expander("View Throw Log"):
                            t_log = p_throw.copy()
                            if 'Date' in t_log.columns:
                                t_log['Date'] = t_log['Date'].dt.strftime('%b %d, %Y')
                
                            name_col = next((c for c in t_log.columns if 'name' in c.lower() and 'activity' not in c.lower()), None)
                            activity_col = next((c for c in t_log.columns if 'activity' in c.lower()), None)
                
                            front_cols = [c for c in [name_col, activity_col, 'Date'] if c in t_log.columns]
                            remaining_cols = [c for c in t_log.columns if c not in front_cols]
                            t_log = t_log[front_cols + remaining_cols]
                
                            st.dataframe(t_log, use_container_width=True, hide_index=True)
                    else:
                        st.info("No Throw data recorded for this date range.")

                with c_col2:
                    st.markdown('<div class="sub-header-title">Batting Swing Summary</div>', unsafe_allow_html=True)
                    if not p_swing.empty:
                        tot_swings = p_swing['Swing Count'].sum() if 'Swing Count' in p_swing.columns else 0
                        tot_swing_pl = p_swing['Sum Swing Max Player Load'].sum() if 'Sum Swing Max Player Load' in p_swing.columns else 0

                        kpi3, kpi4 = st.columns(2)
                        with kpi3:
                            st.markdown(f"""
                                <div class="catapult-card">
                                    <h5>Total Swings</h5>
                                    <h3>{int(tot_swings):,}</h3>
                                    <p>Selected Window</p>
                                </div>
                            """, unsafe_allow_html=True)
                        with kpi4:
                            st.markdown(f"""
                                <div class="catapult-card">
                                    <h5>Swing Max Player Load</h5>
                                    <h3>{tot_swing_pl:.1f}</h3>
                                    <p>Selected Window</p>
                                </div>
                            """, unsafe_allow_html=True)

                        fig_swing = go.Figure()
                        if 'Swing Max Rotation Band 1 Count' in p_swing.columns:
                            fig_swing.add_trace(go.Bar(x=p_swing['Date'], y=p_swing['Swing Max Rotation Band 1 Count'], name='Band 1', marker_color='#F59E0B'))
                            fig_swing.add_trace(go.Bar(x=p_swing['Date'], y=p_swing['Swing Max Rotation Band 2 Count'], name='Band 2', marker_color='#EF4444'))
                            fig_swing.add_trace(go.Bar(x=p_swing['Date'], y=p_swing['Swing Max Rotation Band 3 Count'], name='Band 3', marker_color='#8B5CF6'))

                        fig_swing.update_layout(
                            barmode='stack',
                            title=dict(text="Swing Volume by Rotation Velocity Band", font=dict(size=13, color='#1D1D1F')),
                            xaxis_title="",
                            yaxis_title="Swing Count",
                            height=290,
                            margin=dict(l=10, r=10, t=35, b=10),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10))
                        )
                        st.plotly_chart(fig_swing, use_container_width=True)

                        # Swing Force Vector Split Bar (Forward / Lateral / Vertical %)
                        dir_cols = [
                            'Swing Max Player Load Fwd % (median)',
                            'Swing Max Player Load Side % (median)',
                            'Swing Max Player Load Up % (median)'
                        ]
                        if all(c in p_swing.columns for c in dir_cols):
                            fwd_m = p_swing[dir_cols[0]].median()
                            side_m = p_swing[dir_cols[1]].median()
                            up_m = p_swing[dir_cols[2]].median()
                            if pd.notna(fwd_m) and (fwd_m + side_m + up_m) > 0:
                                fig_dir = go.Figure()
                                fig_dir.add_trace(go.Bar(y=['Swing Plane'], x=[fwd_m], name=f'Forward ({fwd_m:.0f}%)', orientation='h', marker_color='#FF8200'))
                                fig_dir.add_trace(go.Bar(y=['Swing Plane'], x=[side_m], name=f'Lateral ({side_m:.0f}%)', orientation='h', marker_color='#2F80ED'))
                                fig_dir.add_trace(go.Bar(y=['Swing Plane'], x=[up_m], name=f'Vertical ({up_m:.0f}%)', orientation='h', marker_color='#10B981'))
                                fig_dir.update_layout(
                                    barmode='stack',
                                    title=dict(text="Median Swing Load Vector Split (Fwd / Lateral / Vertical)", font=dict(size=12, color='#1D1D1F')),
                                    height=115,
                                    margin=dict(l=10, r=10, t=30, b=10),
                                    xaxis=dict(showticklabels=False, showgrid=False, range=[0, fwd_m + side_m + up_m]),
                                    yaxis=dict(showticklabels=False),
                                    legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5, font=dict(size=10))
                                )
                                st.plotly_chart(fig_dir, use_container_width=True)

                        with st.expander("View Swing Log"):
                            s_log = p_swing.copy()
                            if 'Date' in s_log.columns:
                                s_log['Date'] = s_log['Date'].dt.strftime('%b %d, %Y')
                
                            name_col = next((c for c in s_log.columns if 'name' in c.lower() and 'activity' not in c.lower()), None)
                            activity_col = next((c for c in s_log.columns if 'activity' in c.lower()), None)
                
                            front_cols = [c for c in [name_col, activity_col, 'Date'] if c in s_log.columns]
                            remaining_cols = [c for c in s_log.columns if c not in front_cols]
                            s_log = s_log[front_cols + remaining_cols]
                
                            st.dataframe(s_log, use_container_width=True, hide_index=True)
                    else:
                        st.info("No Swing data recorded for this date range.")


            # =========================================================================
            # PRACTICE SCORE CARD (INDIVIDUAL DRILLDOWN)
            # =========================================================================
            with tab_practice:
                st.markdown('<div class="section-header">Practice Score Card</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                if p_practice.empty and p_swing.empty and p_throw.empty:
                    st.info("No practice data available for the selected date range.")
                else:
                    total_swings = p_swing['Swing Count'].sum() if not p_swing.empty and 'Swing Count' in p_swing.columns else 0
                    total_throws = p_throw['Total Throw Count'].sum() if not p_throw.empty and 'Total Throw Count' in p_throw.columns else 0
                    total_distance = p_practice['Total Distance (y)'].sum() if not p_practice.empty and 'Total Distance (y)' in p_practice.columns else 0

                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Total Swings</h5>
                                <h3>{int(total_swings):,}</h3>
                                <p>Selected Window</p>
                            </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Total Throws</h5>
                                <h3>{int(total_throws):,}</h3>
                                <p>Selected Window</p>
                            </div>
                        """, unsafe_allow_html=True)
                    with c3:
                        st.markdown(f"""
                            <div class="catapult-card">
                                <h5>Total Distance (y)</h5>
                                <h3>{int(total_distance):,}</h3>
                                <p>Selected Window</p>
                            </div>
                        """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sub-header-title">IMA Movement Breakdown</div>', unsafe_allow_html=True)

                    def get_pract_sum(col_name):
                        return int(p_practice[col_name].sum()) if not p_practice.empty and col_name in p_practice.columns else 0

                    ima_a_h, ima_a_m, ima_a_l = get_pract_sum('IMA Accel High'), get_pract_sum('IMA Accel Medium'), get_pract_sum('IMA Accel Low')
                    ima_d_h, ima_d_m, ima_d_l = get_pract_sum('IMA Decel High'), get_pract_sum('IMA Decel Medium'), get_pract_sum('IMA Decel Low')
                    ima_cl_h, ima_cl_m, ima_cl_l = get_pract_sum('IMA CoD Left High'), get_pract_sum('IMA CoD Left Medium'), get_pract_sum('IMA CoD Left Low')
                    ima_cr_h, ima_cr_m, ima_cr_l = get_pract_sum('IMA CoD Right High'), get_pract_sum('IMA CoD Right Medium'), get_pract_sum('IMA CoD Right Low')

                    i1, i2, i3, i4 = st.columns(4)
                    with i1:
                        st.markdown(f"""
                            <div class="assessment-card border-blue" style="height: 100%;">
                                <div class="card-title">IMA Accel (A)</div>
                                <hr style="margin:8px 0; border:none; border-top: 1px solid #EAEAEA;" />
                                <div class="card-metrics" style="line-height: 1.8;">
                                    <strong>High:</strong> {ima_a_h} <br>
                                    <strong>Medium:</strong> {ima_a_m} <br>
                                    <strong>Low:</strong> {ima_a_l}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                    with i2:
                        st.markdown(f"""
                            <div class="assessment-card border-blue" style="height: 100%;">
                                <div class="card-title">IMA Decel (D)</div>
                                <hr style="margin:8px 0; border:none; border-top: 1px solid #EAEAEA;" />
                                <div class="card-metrics" style="line-height: 1.8;">
                                    <strong>High:</strong> {ima_d_h} <br>
                                    <strong>Medium:</strong> {ima_d_m} <br>
                                    <strong>Low:</strong> {ima_d_l}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                    with i3:
                        st.markdown(f"""
                            <div class="assessment-card border-orange" style="height: 100%;">
                                <div class="card-title">IMA CoD Left</div>
                                <hr style="margin:8px 0; border:none; border-top: 1px solid #EAEAEA;" />
                                <div class="card-metrics" style="line-height: 1.8;">
                                    <strong>High:</strong> {ima_cl_h} <br>
                                    <strong>Medium:</strong> {ima_cl_m} <br>
                                    <strong>Low:</strong> {ima_cl_l}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                    with i4:
                        st.markdown(f"""
                            <div class="assessment-card border-orange" style="height: 100%;">
                                <div class="card-title">IMA CoD Right</div>
                                <hr style="margin:8px 0; border:none; border-top: 1px solid #EAEAEA;" />
                                <div class="card-metrics" style="line-height: 1.8;">
                                    <strong>High:</strong> {ima_cr_h} <br>
                                    <strong>Medium:</strong> {ima_cr_m} <br>
                                    <strong>Low:</strong> {ima_cr_l}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    with st.expander("View Daily Practice Log"):
                        if not p_practice.empty:
                            pract_log = p_practice.copy()
                            if 'Date' in pract_log.columns:
                                pract_log['Date'] = pract_log['Date'].dt.strftime('%b %d, %Y')
                            
                            front = [c for c in ['Player Name', 'Date'] if c in pract_log.columns]
                            back = [c for c in pract_log.columns if c not in front]
                            st.dataframe(pract_log[front + back], use_container_width=True, hide_index=True)
                        else:
                            st.info("No detailed practice entries for this window.")


            # =========================================================================
            # TESTING ASSESSMENTS (CARDS + LONGITUDINAL CHARTS + HISTORY TABLES)
            # =========================================================================
            with tab_testing:
                st.markdown('<div class="section-header">Latest Assessment Summary</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                render_assessment_cards()

                # Longitudinal Progress Charts (if multi-date testing exists)
                has_multi_ash = len(p_ash) > 1 and ash_l_col and ash_r_col
                has_multi_cmj = len(p_cmj) > 1 and cmj_h_col
                if has_multi_ash or has_multi_cmj:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="section-header">Longitudinal Progress Trends</div>', unsafe_allow_html=True)
                    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                    t_chart1, t_chart2 = st.columns(2, gap="large")
                    with t_chart1:
                        if has_multi_ash:
                            fig_ash_trend = go.Figure()
                            fig_ash_trend.add_trace(go.Scatter(
                                x=p_ash['Date'], y=p_ash[ash_l_col], name='Left Peak Force (N)',
                                mode='lines+markers', line=dict(color='#FF8200', width=3), marker=dict(size=7)
                            ))
                            fig_ash_trend.add_trace(go.Scatter(
                                x=p_ash['Date'], y=p_ash[ash_r_col], name='Right Peak Force (N)',
                                mode='lines+markers', line=dict(color='#2F80ED', width=3, dash='dot'), marker=dict(size=7)
                            ))
                            fig_ash_trend.update_layout(
                                title=dict(text="ASH Shoulder Force Progression (L vs. R)", font=dict(size=13, color='#1D1D1F')),
                                xaxis=dict(tickformat='%b %d, %Y'),
                                yaxis_title="Force (N)",
                                height=280,
                                margin=dict(l=10, r=10, t=35, b=10),
                                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10))
                            )
                            st.plotly_chart(fig_ash_trend, use_container_width=True)
                        else:
                            st.info("Log multiple ASH test dates to unlock shoulder force progression charts.")

                    with t_chart2:
                        if has_multi_cmj:
                            fig_cmj_trend = go.Figure()
                            fig_cmj_trend.add_trace(go.Scatter(
                                x=p_cmj['Date'], y=p_cmj[cmj_h_col], name='Jump Height (cm)',
                                mode='lines+markers', line=dict(color='#2F80ED', width=3), marker=dict(size=7)
                            ))
                            if cmj_rsi_col and p_cmj[cmj_rsi_col].notna().any():
                                fig_cmj_trend.add_trace(go.Scatter(
                                    x=p_cmj['Date'], y=p_cmj[cmj_rsi_col], name='RSI-m (m/s)',
                                    mode='lines+markers', line=dict(color='#10B981', width=2.5, dash='dot'), marker=dict(size=7),
                                    yaxis='y2'
                                ))
                            fig_cmj_trend.update_layout(
                                title=dict(text="CMJ Jump Height & RSI-m Progression", font=dict(size=13, color='#1D1D1F')),
                                xaxis=dict(tickformat='%b %d, %Y'),
                                yaxis=dict(title="Jump Height (cm)"),
                                yaxis2=dict(title="RSI-m (m/s)", overlaying='y', side='right', showgrid=False),
                                height=280,
                                margin=dict(l=10, r=10, t=35, b=10),
                                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10))
                            )
                            st.plotly_chart(fig_cmj_trend, use_container_width=True)
                        else:
                            st.info("Log multiple CMJ test dates to unlock jump progression charts.")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown('<div class="section-header">Testing History Tables</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                if not p_ash.empty:
                    st.markdown('<div class="sub-header-title">ASH Isometric Shoulder Test History</div>', unsafe_allow_html=True)
                    ash_cols = [c for c in ['Date', ash_l_col, ash_r_col] if c and c in p_ash.columns]
                    ash_tbl = p_ash[ash_cols].copy()
                    if 'Date' in ash_tbl.columns:
                        ash_tbl['Date'] = ash_tbl['Date'].dt.strftime('%b %d, %Y')
                    st.markdown(render_custom_table(ash_tbl), unsafe_allow_html=True)

                if not p_cmj.empty:
                    st.markdown('<div class="sub-header-title">Countermovement Jump History</div>', unsafe_allow_html=True)
                    cmj_cols = [c for c in ['Date', cmj_h_col, cmj_rsi_col] if c and c in p_cmj.columns]
                    cmj_tbl = p_cmj[cmj_cols].copy()
                    if 'Date' in cmj_tbl.columns:
                        cmj_tbl['Date'] = cmj_tbl['Date'].dt.strftime('%b %d, %Y')
                    st.markdown(render_custom_table(cmj_tbl), unsafe_allow_html=True)

                if not p_er.empty:
                    st.markdown('<div class="sub-header-title">External Rotation (ER) ROM History</div>', unsafe_allow_html=True)
                    er_cols = [c for c in ['Date', er_l_col, er_r_col] if c and c in p_er.columns]
                    er_tbl = p_er[er_cols].copy()
                    if 'Date' in er_tbl.columns:
                        er_tbl['Date'] = er_tbl['Date'].dt.strftime('%b %d, %Y')
                    st.markdown(render_custom_table(er_tbl), unsafe_allow_html=True)

                if not p_grip.empty:
                    st.markdown('<div class="sub-header-title">Grip Strength History</div>', unsafe_allow_html=True)
                    grip_cols = [c for c in ['Date', grip_l_col, grip_r_col] if c and c in p_grip.columns]
                    grip_tbl = p_grip[grip_cols].copy()
                    if 'Date' in grip_tbl.columns:
                        grip_tbl['Date'] = grip_tbl['Date'].dt.strftime('%b %d, %Y')
                    st.markdown(render_custom_table(grip_tbl), unsafe_allow_html=True)

                if not p_sprint.empty:
                    st.markdown('<div class="sub-header-title">20 yd Sprint Performance History</div>', unsafe_allow_html=True)
                    sprint_cols = [c for c in ['Date', sprint_time_col] if c and c in p_sprint.columns]
                    sprint_tbl = p_sprint[sprint_cols].copy()
                    if 'Date' in sprint_tbl.columns:
                        sprint_tbl['Date'] = sprint_tbl['Date'].dt.strftime('%b %d, %Y')
                    st.markdown(render_custom_table(sprint_tbl), unsafe_allow_html=True)
