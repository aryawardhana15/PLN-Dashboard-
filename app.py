import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import base64
from groq import Groq
import re

# --- Page Config ---
st.set_page_config(
    page_title="Monitoring Usulan Penggantian MTU",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Light Theme & Custom Header ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

    /* --- Corporate Light Theme (PLN Style) --- */
    html, body, [class*="css"], .stMarkdown, .stText, .stCaption {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #0F172A !important;
        background-color: #F8FAFC;
    }
    
    .stApp {
        background-color: #F8FAFC;
    }

    /* Sidebar - Clean White */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
        box-shadow: 2px 0 10px rgba(0,0,0,0.02);
    }
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #0284C7 !important; /* Corporate Blue */
    }
    
    [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] label {
        color: #334155 !important;
    }

    /* Input Widgets - Professional Look */
    .stMultiSelect div[data-baseweb="select"], 
    .stSelectbox div[data-baseweb="select"], 
    .stTextInput input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
    }
    
    .stMultiSelect span[data-baseweb="tag"] {
        background-color: #E0F2FE !important; 
        color: #0284C7 !important;
        border: 1px solid #BAE6FD;
    }

    /* Header Container - "Asset Health Index" Style */
    .header-container {
        background-color: #169BAE; /* User specific request */
        color: white;
        height: 80px; /* Slightly taller */
        
        /* EXPAND TO FULL WIDTH (Negative Margins to override Streamlit Padding) */
        margin-top: -5rem; /* Pull up to top */
        margin-left: -5rem; /* Pull left to edge */
        margin-right: -5rem; /* Pull right to edge */
        
        padding-left: 6rem; /* Interior padding to align text */
        padding-right: 0; /* Remove right padding to let White Logo Area touch edge */
        
        margin-bottom: 25px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        overflow: hidden;
        position: relative;
        z-index: 99;
    }

    /* Responsive adjustment */
    @media (max-width: 50rem) {
        .header-container {
            margin-left: -1rem;
            margin-right: -1rem;
            padding-left: 1rem;
        }
    }

    /* Left side: Title */
    .header-title-wrapper {
        background-color: #169BAE; /* User specific request */
        height: 100%;
        display: flex;
        align-items: center;
        padding-left: 2rem; /* Restore padding for spacing */
        flex-grow: 1;
    }
    
    .header-title {
        font-size: 1.4rem;
        font-weight: 800;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin: 0;
        color: #ffffff !important;
        white-space: nowrap;
        padding-top: 5px; /* Push down to center uppercase text optically */
    }

    /* Right side container */
    .header-right {
        display: flex;
        height: 100%;
        position: relative;
        align-items: center;
        background-color: transparent; /* Changed from white to transparent to allow image blending */
    }
    
    /* The slash image container */
    .slash-separator {
        height: 100%;
        width: auto;
        display: flex; 
    }
    
    .slash-img {
        height: 80px; /* Match header height exactly */
        width: auto;
        display: block;
    }

    .logo-area {
        height: 100%;
        background-color: white;
        display: flex;
        align-items: center;
        padding-right: 3rem; /* Add padding here inside the white block */
        padding-left: 10px; 
    }
    
    .logo-img {
        height: 45px;
        object-fit: contain;
    }

    /* Metric Cards - Clean & Professional */
    .metric-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px 0 rgba(0, 0, 0, 0.03); /* Soft shadow */
        min-height: 140px; 
        display: flex;
        flex-direction: column;
        justify-content: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    }

    /* Card Status Indicators */
    .metric-box.safe { border-left: 4px solid #0284C7; } /* A: Blue */
    .metric-box.critical { border-left: 4px solid #EF4444; } /* B: Red */
    .metric-box.warning { border-left: 4px solid #F59E0B; } /* C: Orange */
    .metric-box.uprating { border-left: 4px solid #22C55E; } /* D: Green */

    .metric-label { 
        font-size: 0.875rem; 
        color: #64748B !important; 
        text-transform: uppercase; 
        letter-spacing: 0.05em;
        margin-bottom: 8px; 
        font-weight: 600; 
    }
    
    .metric-value { 
        font-size: 2.25rem; 
        font-weight: 700; 
        color: #0F172A !important; 
        line-height: 1.2;
    }
    
    .metric-sub {
        font-size: 0.875rem;
        color: #334155;
        margin-top: 4px;
    }
    
    /* Content Cards / Chart Containers */
    .chart-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05); /* Soft shadow */
        padding: 24px; 
        margin-bottom: 24px;
    }
    
    .chart-title {
        color: #0F172A !important;
        font-size: 1.125rem;
        font-weight: 600;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 12px;
        margin-bottom: 16px;
    }
    
    /* DataTables Overrides - Professional PLN Theme */
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        /* Removed overflow:hidden to prevent disappearance */
    }

    /* Target the table header specifically for "PLN Theme Mix" */
    div[data-testid="stDataFrame"] div[role="columnheader"] {
        background-color: #0284C7 !important; /* PLN Blue Primary */
        color: #FFFFFF !important;            /* White Text */
        font-weight: 700 !important;
        border-bottom: 2px solid #0369a1;
    }
    
    /* Target the table cells */
    div[data-testid="stDataFrame"] div[role="gridcell"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-bottom: 1px solid #F1F5F9;
    }
    
    /* Alternating row effect (Zebra striping) attempt for readability */
    /* Note: Streamlit Glide Grid is canvas based, CSS zebra striping might be limited, 
       but we ensure the base background is white */
    
    /* Fix Streamlit widgets contrast */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    /* Ensure summary table is also light */
    .stDataFrame {
         background-color: white !important;
    }
    
    .stApp > header { background-color: transparent !important; }
    
    /* Remove any scrollbar ugliness */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #F1F5F9; }
    ::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #94A3B8; }
</style>

</style>
""", unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data(ttl=60)
def load_data():
    # LINK SPREADSHEET (Live Fetch):
    csv_url = "https://docs.google.com/spreadsheets/d/1WM4zHhysstk2LXlpRM3bgyJ800O47EyCYn5N5jvYXB4/export?format=csv&gid=815928826"
    try:
        df = pd.read_csv(csv_url, header=2)
        df = df.dropna(subset=['UPT'])
        # Clean column names - remove extra spaces
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        st.error(f"Failed to load data: {e}")
        return pd.DataFrame()

df = load_data()

# --- Helpers ---
def clean_year(val):
    try:
        if pd.isna(val): return None
        s = str(val).split('.')[0]
        match = re.search(r'20\d{2}', s)
        if match: return int(match.group(0))
        return None
    except: return None

def parse_date_custom(date_str):
    formats = ['%d %b %Y', '%d/%m/%Y', '%Y-%m-%d', '%d-%b-%y', '%d %B %Y', '%d-%m-%Y']
    for fmt in formats:
        try: return pd.to_datetime(date_str, format=fmt)
        except: continue
    try: return pd.to_datetime(date_str)
    except: return pd.NaT

def classify_age_metrics(row):
    existing = str(row.get('Umur', '')).strip()
    if existing and existing.lower() not in ['nan', 'none', '', '-']:
        return existing
    try:
        thn = clean_year(row.get('Tahun Buat'))
        if thn:
            age = datetime.now().year - thn
            if age > 25: return 'Sangat Tua'
            if age > 15: return 'Tua'
            return 'Muda'
    except: pass
    return 'Sedang (Default)'

def classify_risk_metrics(row):
    existing = str(row.get('Tingkat Resiko', '')).strip()
    if existing and existing.lower() not in ['nan', 'none', '', '-']:
        return existing
    
    tier = str(row.get('Tier Gardu Induk', '')).lower()
    if 'tier 1' in tier: return 'Sangat Tinggi'
    if 'tier 2' in tier: return 'Tinggi'
    if 'tier 3' in tier: return 'Sedang'
    
    tegangan = str(row.get('Tegangan', '')).lower()
    if '500' in tegangan: return 'Sangat Tinggi'
    if '275' in tegangan: return 'Tinggi'
    if '150' in tegangan: return 'Tinggi'
    if '70' in tegangan: return 'Sedang'
    if '20' in tegangan: return 'Sedang'
    
    return 'Sedang (Default)'

def classify_priority(row):
    """
    Klasifikasi Prioritas berdasarkan Tabel 4.1 (Prioritas Penggantian Peralatan Utama Gardu Induk):
    P0 (Diganti segera):
    - Kondisi Teknis Sangat Buruk (AHI >= 5)
    - ATAU Kondisi Teknis Buruk (AHI >= 4) + Umur Sangat Tua + Resiko Sangat Tinggi
    P1 (Diganti maks 1 tahun):
    - Kondisi Teknis Buruk (AHI >= 4) tapi tidak masuk P0
    """
    try:
        ahi = float(row.get('AHI', 0))
        umur_cal = classify_age_metrics(row).lower()
        resiko_cal = classify_risk_metrics(row).lower()
        
        # P0: Kondisi Teknis Sangat Buruk (AHI >= 5)
        if ahi >= 5:
            return 'P0'
        
        # Kondisi Teknis Buruk (AHI >= 4) -> Cek P0 atau P1
        elif ahi >= 4:
            # P0: Kondisi Teknis Buruk + Umur Sangat Tua + Resiko Sangat Tinggi
            if 'sangat tua' in umur_cal and 'sangat tinggi' in resiko_cal:
                return 'P0'
            else:
                # P1: Kondisi Teknis Buruk tapi tidak memenuhi kriteria P0 di atas
                return 'P1'
        
        # P2 atau Normal untuk kondisi yang lebih baik (AHI < 4)
        elif ahi >= 3:
            return 'P2' 
        else:
            return 'Normal'
    except:
        # Fallback: gunakan Prioritas dari spreadsheet jika ada
        return row.get('Prioritas', 'Unknown')

# --- Category Calculation for Dashboard ---
def calculate_categories(df):
    """
    Calculate categories A, B, C, D based on 'Kriteria Usulan' column
    A: Total Usulan (Total baris data)
    B: Anomali (Kriteria Usulan contains 'Anomali')
    C: Obsolete (Kriteria Usulan contains 'Obsolete' or 'Peremajaan')
    D: Uprating (Kriteria Usulan contains 'Uprating')
    """
    if df.empty:
        return 0, 0, 0, 0
    
    # A: Total Usulan
    A = len(df)
    
    # Check if 'Kriteria Usulan' exists
    kriteria_col = None
    if 'Kriteria Usulan' in df.columns:
        kriteria_col = 'Kriteria Usulan'
    elif 'Kriteria Usulan Penggantian' in df.columns:
        kriteria_col = 'Kriteria Usulan Penggantian'
        
    if kriteria_col:
        kriteria_str = df[kriteria_col].astype(str)
        
        # B: Anomali
        B = len(df[kriteria_str.str.contains('Anomali', case=False, na=False, regex=True)])
        
        # C: Obsolete (include Peremajaan)
        C = len(df[kriteria_str.str.contains('Obsolete|Obsolate|Peremajaan', case=False, na=False, regex=True)])
        
        # D: Uprating
        D = len(df[kriteria_str.str.contains('Uprating', case=False, na=False, regex=True)])
    else:
        B, C, D = 0, 0, 0
    
    return A, B, C, D

# --- Helper for AI Chart Insight ---
def get_chart_insight(client, context, chart_type):
    try:
        if chart_type == 'scatter':
            prompt = f"""
            Anda adalah Ahli Aset PLN. Analisa data 'Scatter Plot: Umur vs AHI' berikut:
            {context}
            
            Fokus: Identifikasi anomali 'Premature Failure' (Aset Muda tapi AHI Buruk/Tinggi).
            Berikan 3 poin rekomendasi teknis singkat.
            """
        else: # heatmap
            prompt = f"""
            Anda adalah Ahli Aset PLN. Analisa data 'Risk Matrix' berikut:
            {context}
            
            Fokus: Evaluasi profil risiko portofolio. Apakah mayoritas aset ada di 'Danger Zone' (AHI Buruk + Resiko Tinggi)?
            Berikan kesimpulan risiko sistemik singkat.
            """
            
        chat = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        return chat.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# --- Sidebar ---
with st.sidebar:
    st.markdown("## Filter Dashboard")
    st.caption("Monitoring Usulan Penggantian MTU")
    st.write("---")
    
    if not df.empty:
        # Calculate Umur and Resiko first (needed for priority calculation)
        if 'AHI' in df.columns:
            df['Umur_Auto'] = df.apply(classify_age_metrics, axis=1)
            df['Resiko_Auto'] = df.apply(classify_risk_metrics, axis=1)
        
        # Use original Prioritas from spreadsheet if exists and valid, otherwise calculate
        if 'Prioritas' in df.columns:
            # Check if Prioritas column has valid values
            prioritas_valid = df['Prioritas'].notna() & (df['Prioritas'].astype(str).str.strip() != '') & (df['Prioritas'].astype(str).str.strip() != 'nan')
            
            if prioritas_valid.any():
                # Use original Prioritas from spreadsheet, but calculate for missing/invalid values
                df['Prioritas_Display'] = df['Prioritas'].copy()
                
                # Calculate for rows with missing/invalid Prioritas
                if 'AHI' in df.columns:
                    missing_mask = ~prioritas_valid
                    if missing_mask.any():
                        df.loc[missing_mask, 'Prioritas_System'] = df.loc[missing_mask].apply(classify_priority, axis=1)
                        df.loc[missing_mask, 'Prioritas_Display'] = df.loc[missing_mask, 'Prioritas_System']
            else:
                # All values are invalid, calculate all
                if 'AHI' in df.columns:
                    df['Prioritas_System'] = df.apply(classify_priority, axis=1)
                    df['Prioritas_Display'] = df['Prioritas_System']
                else:
                    df['Prioritas_Display'] = 'Unknown'
        elif 'AHI' in df.columns:
            # No Prioritas column, calculate all
            df['Prioritas_System'] = df.apply(classify_priority, axis=1)
            df['Prioritas_Display'] = df['Prioritas_System']
        else:
            df['Prioritas_Display'] = 'Unknown'

        # Create 'Prioritas_Finale' that fills empty spreadsheet Priority with System Calculation
        # This is strictly for Data Table and visual consistency
        if 'Prioritas' in df.columns:
            def merge_priority(row):
                orig = str(row['Prioritas']).strip()
                if orig.lower() in ['p0', 'p1', 'p2', 'normal'] and orig != 'nan':
                    return orig
                # If orig is empty/nan/unknown, use system calc
                sys_calc = row.get('Prioritas_System', '')
                if not sys_calc and 'AHI' in row: 
                    return classify_priority(row)
                return sys_calc
            
            # Ensure Prioritas_System exists for all before merging
            if 'Prioritas_System' not in df.columns and 'AHI' in df.columns:
                df['Prioritas_System'] = df.apply(classify_priority, axis=1)
                
            df['Prioritas_Finale'] = df.apply(merge_priority, axis=1)
        elif 'Prioritas_Display' in df.columns:
            df['Prioritas_Finale'] = df['Prioritas_Display']
        else:
             df['Prioritas_Finale'] = 'Unknown'


        # Filter UPT - default semua UPT terpilih
        upt_list = sorted(list(df['UPT'].dropna().unique()))
        if upt_list:
            selected_upt = st.multiselect("UPT", upt_list, default=upt_list)
            # Jika tidak ada yang dipilih, gunakan semua UPT (default behavior)
            if not selected_upt:
                selected_upt = upt_list
            # Simpan di session state untuk digunakan di tabel summary
            st.session_state['selected_upt'] = selected_upt
            filtered_df = df[df['UPT'].isin(selected_upt)]
        else:
            filtered_df = df
            st.session_state['selected_upt'] = []
            selected_upt = []
        
        # --- Filter Kategori Group (Anomali, Obsolete, Uprating) ---
        # Ini permintaan user: "buatkan filter juag untuk anomaly, obsolotate dan juga uprating"
        if 'Kriteria Usulan' in df.columns:
            def get_kategori_group(val):
                s = str(val).lower()
                if 'anomali' in s: return 'Anomali'
                if 'obsolete' in s or 'peremajaan' in s or 'obsolate' in s: return 'Obsolete'
                if 'uprating' in s: return 'Uprating'
                return 'Lainnya'
            
            # Kita buat column temporary di filtered_df untuk filtering
            filtered_df.loc[:, 'Kategori_Group'] = filtered_df['Kriteria Usulan'].apply(get_kategori_group)
            
            group_list = ['Anomali', 'Obsolete', 'Uprating', 'Lainnya']
            # Filter hanya group yang ada di data
            avail_groups = sorted(filtered_df['Kategori_Group'].unique())
            
            selected_groups = st.multiselect("Filter Kategori Utama", avail_groups, default=avail_groups)
            
            if not selected_groups:
                selected_groups = avail_groups
            
            # Apply Filter
            filtered_df = filtered_df[filtered_df['Kategori_Group'].isin(selected_groups)]
        # -----------------------------------------------------------
        
        # Simpan filtered_df sebelum filter Kriteria (yg detail)/Tahun untuk perhitungan per UPT
        filtered_df_before_criteria = filtered_df.copy()
        
        # Filter Kriteria Usulan - default semua kriteria terpilih
        # IMPORTANT: Get kriteria list from ALL selected UPTs, not just filtered_df
        # This ensures all criteria from all selected UPTs are available
        if 'Kriteria Usulan' in df.columns and not df.empty:
            # Get kriteria from all data for selected UPTs (before any other filters)
            # Use selected_upt from the variable above
            if selected_upt:
                df_selected_upts = df[df['UPT'].isin(selected_upt)]
            else:
                df_selected_upts = df
            kriteria_list = sorted(list(df_selected_upts['Kriteria Usulan'].dropna().unique()))
            
            if kriteria_list:
                selected_kriteria = st.multiselect("Kriteria Usulan", kriteria_list, default=kriteria_list)
                # Jika tidak ada yang dipilih, gunakan semua kriteria (default behavior)
                if not selected_kriteria:
                    selected_kriteria = kriteria_list
                # Simpan di session state
                st.session_state['selected_kriteria'] = selected_kriteria
                # Apply filter to filtered_df
                # Handle NaN/None values - include them if they exist
                if 'Kriteria Usulan' in filtered_df.columns:
                    # Filter: include rows where Kriteria Usulan is in selected_kriteria OR is NaN/None
                    mask = filtered_df['Kriteria Usulan'].isin(selected_kriteria) | filtered_df['Kriteria Usulan'].isna()
                    filtered_df = filtered_df[mask]
            else:
                st.session_state['selected_kriteria'] = []
        elif 'Kriteria Usulan' in filtered_df.columns and not filtered_df.empty:
            # Fallback: use filtered_df if df doesn't have the column
            kriteria_list = sorted(list(filtered_df['Kriteria Usulan'].dropna().unique()))
            if kriteria_list:
                selected_kriteria = st.multiselect("Kriteria Usulan", kriteria_list, default=kriteria_list)
                if not selected_kriteria:
                    selected_kriteria = kriteria_list
                st.session_state['selected_kriteria'] = selected_kriteria
                filtered_df = filtered_df[filtered_df['Kriteria Usulan'].isin(selected_kriteria)]
            else:
                st.session_state['selected_kriteria'] = []
        else:
            st.session_state['selected_kriteria'] = []
        
        # Filter Tahun Usulan - default semua tahun terpilih
        # IMPORTANT: Get tahun list from ALL selected UPTs, not just filtered_df
        plan_cols = [c for c in df.columns if 'tahun usulan' in c.lower() or 'rencana tahun' in c.lower()]
        plan_col = plan_cols[0] if plan_cols else None
        if plan_col and not df.empty:
            # Get tahun from all data for selected UPTs (before any other filters)
            if selected_upt:
                df_selected_upts = df[df['UPT'].isin(selected_upt)].copy()
            else:
                df_selected_upts = df.copy()
            
            # Create Clean_Year_Plan untuk semua data UPT yang dipilih
            df_selected_upts['Clean_Year_Plan'] = df_selected_upts[plan_col].apply(clean_year)
            available_years = sorted([y for y in df_selected_upts['Clean_Year_Plan'].dropna().unique() if y is not None])
            
            if available_years:
                selected_years = st.multiselect("Tahun Usulan", available_years, default=available_years)
                # Jika tidak ada yang dipilih, gunakan semua tahun (default behavior)
                if not selected_years:
                    selected_years = available_years
                # Simpan di session state
                st.session_state['selected_years'] = selected_years
                # Apply to filtered_df
                # Handle NaN/None values - include them if they exist
                if plan_col in filtered_df.columns:
                    filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)
                    # Filter: include rows where Clean_Year_Plan is in selected_years OR is NaN/None
                    mask = filtered_df['Clean_Year_Plan'].isin(selected_years) | filtered_df['Clean_Year_Plan'].isna()
                    filtered_df = filtered_df[mask]
            else:
                st.session_state['selected_years'] = []
                if plan_col in filtered_df.columns:
                    filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)
                else:
                    filtered_df['Clean_Year_Plan'] = None
        else:
            filtered_df['Clean_Year_Plan'] = None
            st.session_state['selected_years'] = []
        
        # Filter Tahun Disetujui - default semua tahun terpilih
        approval_cols = [c for c in filtered_df.columns if 'no surat' in c.lower() or 'tahun disetujui' in c.lower()]
        if approval_cols and not filtered_df.empty:
            approval_col = approval_cols[0]
            # Extract year from No Surat Usulan if it contains year
            if 'Clean_Year_Approval' not in filtered_df_before_criteria.columns:
                filtered_df_before_criteria['Clean_Year_Approval'] = filtered_df_before_criteria[approval_col].apply(clean_year)
            filtered_df['Clean_Year_Approval'] = filtered_df[approval_col].apply(clean_year)
            available_approval_years = sorted([y for y in filtered_df['Clean_Year_Approval'].dropna().unique() if y is not None])
            if available_approval_years:
                selected_approval_years = st.multiselect("Tahun Disetujui", available_approval_years, default=available_approval_years)
                # Jika tidak ada yang dipilih, gunakan semua tahun (default behavior)
                if not selected_approval_years:
                    selected_approval_years = available_approval_years
                # Simpan di session state
                st.session_state['selected_approval_years'] = selected_approval_years
                # Handle NaN/None values - include them if they exist
                mask = filtered_df['Clean_Year_Approval'].isin(selected_approval_years) | filtered_df['Clean_Year_Approval'].isna()
                filtered_df = filtered_df[mask]
            else:
                st.session_state['selected_approval_years'] = []
        else:
            filtered_df['Clean_Year_Approval'] = None
            st.session_state['selected_approval_years'] = []
            
        
        st.write("---")
        # Removed Filter Tambahan as per user request

            
        st.caption(f"Menampilkan {len(filtered_df)} usulan")
        
        st.write("---")
        with st.expander("Info Kategori & Prioritas"):
            st.markdown("""
            **Kategori (Berdasarkan Kolom Kriteria Usulan):**
            - **A (Jumlah Usulan)**: Total semua data usulan
            - **B (Anomali)**: Kriteria 'Anomali'
            - **C (Obsolete)**: Kriteria 'Obsolete' atau 'Peremajaan'
            - **D (Uprating)**: Kriteria 'Uprating'
            
            
            **Logika Prioritas (Tabel 4.1):**
            - **P0** (Diganti segera):
              - Kondisi Teknis Sangat Buruk (AHI ≥ 5)
              - ATAU Kondisi Teknis Buruk (AHI ≥ 4) + Umur Sangat Tua + Resiko Sangat Tinggi
            - **P1** (Diganti maks 1 tahun):
              - Kondisi Teknis Buruk (AHI ≥ 4) tapi tidak masuk P0
            
            *Catatan: Prioritas akan otomatis dihitung (P0/P1) jika kolom Prioritas di data kosong.*
            """)

    else:
        filtered_df = pd.DataFrame()
        
    st.write("---")
    if st.button("Reload Data", type="primary"):
        st.cache_data.clear()
        st.rerun()

# --- Main Content ---

if filtered_df.empty:
    st.warning("No Data Available. Please check connection or filters.")
else:
    # Header Title with Custom Design
    # Logos: Using direct URLs to reliable sources
    pln_logo = "https://upload.wikimedia.org/wikipedia/commons/2/20/Logo_PLN.png"
    # Danantara: Using placeholder/text if not stable, but user wants 2 logos. 
    # Since I don't have a reliable Danantara PNG URL, I will use a generic placeholder or the one found if it works.
    # I'll use a placeholder structure for the second logo 
    danantara_logo = "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Plus_symbol.svg/1200px-Plus_symbol.svg.png" # Placeholder/Generic if Danantara not available direct hotline
    # Actually, let's try to match the "Danantara" text or logo if possible.
    # The user provided an image. The second logo is next to PLN. 
    # I will put a placeholder image with alt text.
    
    # Function to load local image as base64
    def get_img_as_base64(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
            return base64.b64encode(data).decode('utf-8').strip()

    # Determine Danantara/Garis logo source
    garis_path = "assets/garis2.png"
    if os.path.exists(garis_path):
        garis_base64 = get_img_as_base64(garis_path)
        danantara_logo = f"data:image/png;base64,{garis_base64}"
    else:
        # Fallback
        danantara_logo = "https://cdn-icons-png.flaticon.com/512/9312/9312231.png"

    # Header HTML - Minimized to prevent rendering errors
    # Using flexbox classes defined in CSS
    st.markdown(f"""
    <div class="header-container">
        <div class="header-title-wrapper">
            <div class="header-title">MONITORING USULAN PENGGANTIAN MTU</div>
        </div>
        <div class="header-right">
            <div class="slash-separator" style="margin-right: -2px;">
                <img src="{danantara_logo}" class="slash-img" style="height: 80px; width: auto; display: block;">
            </div>
            <div class="logo-area">
                 <img src="{pln_logo}" class="logo-img" title="PLN Logo" style="height: 45px;">
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Navbar Filter (Request: "filter untuk yang di navbarnya juga ya") ---
    nav_filter = st.radio(
        "Filter Tampilan Utama:",
        ["All Data", "Anomali", "Obsolete", "Uprating"],
        horizontal=True,
        label_visibility="collapsed",
        key="nav_filter_main"
    )
    
    # Apply Navbar Filter (Direct String Logic for Robustness)
    # Determine the correct column name for Kriteria Usulan
    kriteria_col_nav = None
    if 'Kriteria Usulan' in filtered_df.columns:
        kriteria_col_nav = 'Kriteria Usulan'
    elif 'Kriteria Usulan Penggantian' in filtered_df.columns:
        kriteria_col_nav = 'Kriteria Usulan Penggantian'

    if nav_filter == "Anomali":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Anomali', case=False, na=False)]
            st.info(f"Menampilkan data kategori: **Anomali**")
    elif nav_filter == "Obsolete":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Obsolete|Peremajaan|Obsolate', case=False, na=False, regex=True)]
            st.info(f"Menampilkan data kategori: **Obsolete/Peremajaan**")
    elif nav_filter == "Uprating":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Uprating', case=False, na=False)]
            st.info(f"Menampilkan data kategori: **Uprating**")
    # ------------------------------------------------------------------------

    # Calculate Categories A, B, C, D (Recalculate based on current filtered view)
    A, B, C, D = calculate_categories(filtered_df)
    
    # Ensure Prioritas_Display exists
    p_col = 'Prioritas_Display'
    if p_col not in filtered_df.columns: 
        filtered_df[p_col] = filtered_df.get('Prioritas', 'Unknown')
    
    # Ensure Clean_Year_Plan exists (already handled in sidebar, but double check)
    plan_cols = [c for c in filtered_df.columns if 'tahun usulan' in c.lower() or 'rencana tahun' in c.lower()]
    plan_col = plan_cols[0] if plan_cols else None
    if plan_col and 'Clean_Year_Plan' not in filtered_df.columns:
        filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)

    # Display Category Metrics (Dynamic based on Filter)
    # Request: "klo aku pencet yang anomali, anomalinya aja yang keluar ya" -> Show relevant boxes only
    
    def metric_html(label, value, sub, status="safe"):
        return f"""
        <div class="metric-box {status}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
        """
    
    if nav_filter == "All Data":
        col1, col2, col3, col4 = st.columns(4, gap="medium")
        with col1: st.markdown(metric_html("A: Jumlah Usulan", A, "Total Data", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("B: Anomali", B, "Kriteria: Anomali", "critical"), unsafe_allow_html=True)
        with col3: st.markdown(metric_html("C: Obsolete", C, "Kriteria: Obsolete/Peremajaan", "warning"), unsafe_allow_html=True)
        with col4: st.markdown(metric_html("D: Uprating", D, "Kriteria: Uprating", "safe"), unsafe_allow_html=True)
    elif nav_filter == "Anomali":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Anomali", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("B: Anomali", B, "Kriteria: Anomali", "critical"), unsafe_allow_html=True)
    elif nav_filter == "Obsolete":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Obsolete", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("C: Obsolete", C, "Kriteria: Obsolete/Peremajaan", "warning"), unsafe_allow_html=True)
    elif nav_filter == "Uprating":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Uprating", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("D: Uprating", D, "Kriteria: Uprating", "safe"), unsafe_allow_html=True)
    
    # Display Info
    st.markdown(f'<div style="text-align: center; color: #94a3b8; margin: 10px 0; font-size: 1.1rem;">Total Usulan (A): {A} item</div>', unsafe_allow_html=True)
    
    # --- Statistik Prioritas (Request: "anomalynya p0 dan p1 nya juga kehitung") ---
    # Modified: Show ONLY when "Anomali" is selected
    if nav_filter == "Anomali" and 'Prioritas_Finale' in filtered_df.columns:
        p0_count = len(filtered_df[filtered_df['Prioritas_Finale'].astype(str) == 'P0'])
        p1_count = len(filtered_df[filtered_df['Prioritas_Finale'].astype(str) == 'P1'])
        
        st.markdown('<div class="chart-title" style="margin-top: 20px;">Statistik Prioritas (Filtered)</div>', unsafe_allow_html=True)
        kp0, kp1 = st.columns(2)
        with kp0: st.markdown(metric_html("Jumlah P0", p0_count, "Prioritas Tertinggi (Segera)", "critical"), unsafe_allow_html=True)
        with kp1: st.markdown(metric_html("Jumlah P1", p1_count, "Prioritas Tinggi (< 1 Thn)", "warning"), unsafe_allow_html=True)
    # -------------------------------------------------------------------------------

    # Visualization - Bar Chart for Categories A, B, C, D
    # Light Layout for Plotly
    light_layout = dict(
        paper_bgcolor='rgba(255,255,255,0)', 
        plot_bgcolor='rgba(255,255,255,0)', 
        font=dict(color='#64748B'), 
        xaxis=dict(showgrid=True, gridcolor='#F1F5F9'), 
        yaxis=dict(showgrid=True, gridcolor='#F1F5F9'),
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Kategori Usulan (A, B, C, D)</div>', unsafe_allow_html=True)
    
    # Create bar chart data
    category_data = pd.DataFrame({
        'Kategori': ['A', 'B', 'C', 'D'],
        'Jumlah': [A, B, C, D],
        'Label': ['Jumlah Usulan', 'Anomali', 'Obsolete', 'Uprating']
    })
    
    fig_cat = px.bar(
        category_data, 
        x='Kategori', 
        y='Jumlah',
        text='Jumlah',
        labels={'Kategori': 'Kategori', 'Jumlah': 'Jumlah Usulan'},
        color='Kategori',
        color_discrete_map={'A': '#0284C7', 'B': '#EF4444', 'C': '#F59E0B', 'D': '#22C55E'}
    )
    fig_cat.update_traces(textposition='outside')
    fig_cat.update_traces(textposition='outside')
    fig_cat.update_layout(**light_layout)
    fig_cat.update_layout(
        height=400,
        showlegend=False,
        xaxis_title="Kategori",
        yaxis_title="Jumlah Usulan"
    )
    st.plotly_chart(fig_cat, use_container_width=True, config={'displayModeBar':False})
    st.markdown('</div>', unsafe_allow_html=True)

    # Table Summary per UPT
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Summary Usulan per UPT</div>', unsafe_allow_html=True)
    
    if not filtered_df.empty:
        # Get all selected UPTs from session state (UPTs yang dipilih di filter)
        # Ini memastikan semua UPT yang dipilih muncul di tabel, meskipun tidak ada data setelah filter Kriteria
        if 'selected_upt' in st.session_state and st.session_state['selected_upt']:
            all_selected_upts = st.session_state['selected_upt']
        else:
            # Fallback: get from filtered_df's unique UPTs
            all_selected_upts = sorted(list(filtered_df['UPT'].dropna().unique()))
        
        # Group by UPT and calculate categories - show ALL selected UPTs
        # Gunakan filtered_df yang sudah difilter dengan semua filter (UPT, Kriteria, Tahun)
        upt_summary = []
        for upt in sorted(all_selected_upts):
            # Get data for this UPT from filtered_df (setelah semua filter: UPT, Kriteria, Tahun, dll)
            upt_df = filtered_df[filtered_df['UPT'] == upt]
            upt_A, upt_B, upt_C, upt_D = calculate_categories(upt_df)
            upt_summary.append({
                'UPT': upt,
                'UPT': upt,
                'A: Jumlah Usulan': upt_A,
                'B: Anomali': upt_B,
                'C: Obsolete': upt_C,
                'D: Uprating': upt_D
            })
        
        # Add Total row for all UPT combined
        upt_summary.append({
            'UPT': 'TOTAL (Semua UPT)',
            'A: Jumlah Usulan': A,
            'B: Anomali': B,
            'C: Obsolete': C,
            'D: Uprating': D
        })
        
        summary_df = pd.DataFrame(upt_summary)
        
        # Display with styling for total row
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data untuk ditampilkan.")
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Advanced Analytics (moved to expander)
    with st.expander("📊 Advanced Analytics (Scatter Plot & Risk Matrix)", expanded=False):
        c_scatter, c_heat = st.columns([1.5, 1], gap="large")
        
        with c_scatter:
            st.markdown('<div class="chart-box">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">Deteksi Anomali: Umur vs Kesehatan (AHI)</div>', unsafe_allow_html=True)
            
            if 'Tahun Buat' in filtered_df.columns and 'AHI' in filtered_df.columns:
                def get_age_num(row):
                    try: 
                        t = clean_year(row['Tahun Buat'])
                        if t: return datetime.now().year - t
                    except: pass
                    return None
                    
                filtered_df['Umur_Num'] = filtered_df.apply(get_age_num, axis=1)
                
                fig_scat = px.scatter(
                    filtered_df, 
                    x="Umur_Num", 
                    y="AHI", 
                    color="Merk",
                    size="AHI",
                    hover_data=['UPT', 'Merk', 'Tahun Buat'],
                    color_discrete_sequence=px.colors.qualitative.Bold
                )
                
                fig_scat.add_hline(y=4, line_dash="dash", line_color="#ef4444", annotation_text="Kritis (AHI 4+)")
                fig_scat.update_layout(**light_layout)
                fig_scat.update_layout(
                    xaxis_title="Umur Aset (Tahun)",
                    yaxis_title="Health Index (AHI)",
                    height=400,
                    showlegend=True
                )
                st.plotly_chart(fig_scat, use_container_width=True, config={'displayModeBar':False})
            else:
                st.info("Data Tahun Buat / AHI tidak lengkap.")
            st.markdown('</div>', unsafe_allow_html=True)

        with c_heat:
            st.markdown('<div class="chart-box">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">Risk Matrix (AHI vs Resiko)</div>', unsafe_allow_html=True)
            
            if 'Resiko_Auto' in filtered_df.columns and 'AHI' in filtered_df.columns:
                risk_matrix = filtered_df.groupby(['Resiko_Auto', 'AHI']).size().reset_index(name='Count')
                
                fig_heat = px.density_heatmap(
                    risk_matrix, 
                    x="AHI", 
                    y="Resiko_Auto", 
                    z="Count", 
                    color_continuous_scale="Reds",
                    text_auto=True
                )
                
                fig_heat = px.density_heatmap(
                    risk_matrix, 
                    x="AHI", 
                    y="Resiko_Auto", 
                    z="Count", 
                    color_continuous_scale="Reds",
                    text_auto=True
                )
                
                fig_heat.update_layout(**light_layout)
                fig_heat.update_layout(
                    xaxis_title="Health Index (AHI)",
                    yaxis_title="Tingkat Resiko (Auto)",
                    height=400
                )
                st.plotly_chart(fig_heat, use_container_width=True, config={'displayModeBar':False})
            else:
                st.info("Data Resiko_Auto / AHI tidak lengkap.")
            st.markdown('</div>', unsafe_allow_html=True)

    # Detail Data Table
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Detail Data Usulan</div>', unsafe_allow_html=True)
    
    # 1. Prepare Columns to Show
    # Define a logical order for known spreadsheet columns
    desired_order = [
         'UPT', 'Gardu Induk', 'Bay', 'Merk', 'Tipe', 'No Seri', 'Tahun Buat', 'Umur',
         'Tier Gardu Induk', 'Tingkat Resiko', 'Kondisi Teknis (AHI dan 149)', 'AHI',
         'Kriteria Usulan', 'Kriteria Usulan Penggantian', 'Prioritas_Finale', 
         'Rencana Tahun Usulan', 'Clean_Year_Plan', 'No Surat Usulan', 'Tahun Disetujui',
         'Catatan/Keterangan', 'Subsistem', 'Peruntukan', 'TechIdNumber', 'Tanggal Uji Terakhir'
    ]
    
    show_cols = []
    
    # Add columns from desired_order if they exist in filtered_df
    # 1. Prepare Columns to Show
    # Request: "ambil datanya sampai kolom AB saja"
    # Column AB is the 28th column (0-indexed 0 to 27)
    
    # Get strict list of original columns up to index 28
    original_cols = list(df.columns)
    limit_index = 28 # A-Z is 26, AA=27, AB=28
    
    target_cols = original_cols[:limit_index]
    
    # Filter to ensure they exist in filtered_df (they should)
    display_cols = [col for col in target_cols if col in filtered_df.columns]
    
    # Create a copy for table display to apply local filters
    table_df = filtered_df[display_cols].copy()
    
    # 2. Local Table Filters (Expander)
    # Request: "buatkan filter perkolomnya ya sesuai kategori masing masing kolom"
    
    with st.expander("🔎 Filter Tabel Detail (Drill Down)", expanded=False):
        st.caption("Filter ini hanya mempengaruhi tabel di bawah, tidak merubah grafik di atas.")
        
        # Create dynamic filters based on columns
        # We split into 3 columns per row
        f_cols = st.columns(3)
        
        # FIX: Initialize mask with same index as table_df to avoid IndexingError
        filter_mask = pd.Series(True, index=table_df.index)
        
        # Iterate over display columns and create widgets
        for i, col in enumerate(display_cols):
            with f_cols[i % 3]:
                # Check data type
                unique_vals = sorted(list(table_df[col].astype(str).unique()))
                
                # If distinct values are reasonable number, use expander with checkboxes ("Dropdown Centang")
                if len(unique_vals) < 50:
                    selected_vals = []
                    with st.expander(f"{col}", expanded=False):
                        # Show checkboxes for each unique value
                        for idx, val in enumerate(unique_vals):
                            # Use unique key for each checkbox
                            if st.checkbox(str(val), key=f"fchk_{col}_{idx}"):
                                selected_vals.append(val)
                                
                    if selected_vals:
                        # Update mask
                        filter_mask = filter_mask & table_df[col].astype(str).isin(selected_vals)
                else:
                    # Too many values, use text search
                    txt = st.text_input(f"Cari {col}", key=f"tbl_search_{col}")
                    if txt:
                        filter_mask = filter_mask & table_df[col].astype(str).str.contains(txt, case=False, na=False)

    # Apply Local Filter
    if not table_df.empty:
        table_df = table_df[filter_mask]

    # 3. Display Table
    if not table_df.empty:
        st.dataframe(table_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data yang cocok dengan filter tabel.")
    
    st.markdown('</div>', unsafe_allow_html=True)
