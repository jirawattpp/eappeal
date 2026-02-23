import streamlit as st
import pandas as pd
import io
from datetime import datetime
import streamlit.components.v1 as components

def main():
    return

# Configure page with modern, minimal, pastel theme
st.set_page_config(
    page_title="E-Appeal Converter",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern minimal pastel design
st.markdown("""
<style>
    :root {
        --g-white: #ffffff;
        --g-blue: #1e40af;
        --g-navy: #0b1f4a;
        --g-red: #dc2626;
        --g-yellow: #fbbf24;
        --g-text: #0b1f4a;
    }
    .stApp {
        background: linear-gradient(180deg, #ffffff 0%, #e6f0ff 100%) !important;
        color: var(--g-text) !important;
    }
    html, body, [class*="css"] {
        color: var(--g-text) !important;
    }
    h1, h2, h3, h4, h5, h6 {
        color: var(--g-navy) !important;
    }
    a {
        color: var(--g-blue) !important;
    }
    .stButton > button {
        background: linear-gradient(90deg, var(--g-blue) 0%, var(--g-navy) 100%) !important;
        border: 1px solid rgba(11, 31, 74, 0.35) !important;
        color: var(--g-white) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover {
        filter: brightness(1.02);
    }
    .stButton > button p,
    .stButton > button span {
        color: var(--g-white) !important;
        font-weight: 600 !important;
    }
    .stDownloadButton > button {
        background: linear-gradient(90deg, var(--g-yellow) 0%, #ffd86b 100%) !important;
        border: 1px solid rgba(11, 31, 74, 0.35) !important;
        color: var(--g-navy) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }
    .stDownloadButton > button p,
    .stDownloadButton > button span {
        color: var(--g-navy) !important;
        font-weight: 700 !important;
    }
    div[data-testid="stAlert"] {
        border-radius: 10px !important;
        border: 1px solid rgba(11, 31, 74, 0.20) !important;
    }
    div[data-testid="stAlert"],
    div[data-testid="stAlert"] * {
        color: var(--g-navy) !important;
    }
    div[data-testid="stAlert"] a {
        color: var(--g-blue) !important;
    }
    div[data-testid="stFileUploader"],
    div[data-testid="stFileUploader"] * {
        color: var(--g-navy) !important;
    }
    div[data-testid="stFileUploader"] {
        background-color: transparent !important;
        background-image: none !important;
    }
    div[data-testid="stFileUploaderDropzone"] {
        background-color: #1e40af !important;
        background-image: none !important;
        border: 2px dashed rgba(251, 191, 36, 0.85) !important;
        border-radius: 12px !important;
    }
    div[data-testid="stFileUploaderDropzone"] * {
        background-color: transparent !important;
        background-image: none !important;
        background: transparent !important;
    }
    div[data-testid="stFileUploaderDropzoneInstructions"],
    div[data-testid="stFileUploaderDropzoneInstructions"] * {
        color: var(--g-yellow) !important;
    }
    div[data-testid="stFileUploader"] button {
        background: var(--g-red) !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        border-radius: 10px !important;
    }
    div[data-testid="stFileUploader"] button,
    div[data-testid="stFileUploader"] button * {
        color: var(--g-white) !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown("""
# 📊 E-Appeal Converter v1.2
*Modern Data Processing Tool for Healthcare Appeals*
""")

# Initialize session state
if 'person_data' not in st.session_state:
    st.session_state.person_data = None
if 'appeal_data' not in st.session_state:
    st.session_state.appeal_data = None
if 'hospital_data' not in st.session_state:
    st.session_state.hospital_data = None
if 'processed_result' not in st.session_state:
    st.session_state.processed_result = None
if 'reset_nonce' not in st.session_state:
    st.session_state.reset_nonce = 0

def clean_data(df):
    """Data cleaning: strip whitespace, remove .0, convert to string"""
    df = df.copy()
    for col in df.columns:
        if col.lower() == 'hn':
            # Keep HN as string to preserve leading zeros
            df[col] = df[col].astype(str).str.strip()
            # Remove .0 but preserve existing leading zeros
            df[col] = df[col].str.replace(r'\.0$', '', regex=True)
            # Pad with leading zeros to 9 digits
            df[col] = df[col].apply(lambda x: x.zfill(9) if x.isdigit() else x)
        else:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].str.replace(r'\.0$', '', regex=True)
    return df

def mask_sensitive_data(df):
    """Mask sensitive data for display"""
    df_display = df.copy()
    if 'cid' in df_display.columns:
        df_display['cid'] = df_display['cid'].apply(lambda x: str(x)[:3] + 'xxx' + str(x)[-3:] if len(str(x)) > 6 else 'xxx')
    if 'ptname' in df_display.columns:
        df_display['ptname'] = df_display['ptname'].apply(lambda x: str(x) + 'xxxx' if len(str(x)) > 0 else 'xxxx')
    return df_display

def load_uploaded_file(uploaded_file):
    """Load uploaded file with error handling"""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        df = clean_data(df)
        df.columns = [str(c).strip().lower() for c in df.columns]
        return df
    except Exception as e:
        st.toast(f"Error loading file: {e}", icon="❌")
        return None
    return None

# Step 1: Person Data Upload
with st.container():
    st.markdown("""
    ### Upload Person Data
    Upload person data containing CID, HN, and PTNAME for lookup.
    """)
    
    uploaded_person = st.file_uploader(
        "Choose person file", 
        type=['xlsx', 'xls', 'csv'],
        key=f"person_upload_{st.session_state.reset_nonce}"
    )
    
    if uploaded_person is not None:
        person_df = load_uploaded_file(uploaded_person)
        if person_df is not None:
            # Check required columns (case insensitive)
            df_cols_lower = [col.lower() for col in person_df.columns]
            required_cols = ['cid', 'hn', 'ptname']
            missing_cols = [col for col in required_cols if col not in df_cols_lower]
            if missing_cols:
                st.warning(f"Missing required columns: {missing_cols}")
            else:
                st.success(f"Person data loaded! ({len(person_df)} records)")
                # Show masked data for display
                display_df = mask_sensitive_data(person_df)
                st.dataframe(display_df.head())
                
                # Store in session state
                st.session_state.person_data = person_df
                st.session_state.appeal_data = None
                st.session_state.hospital_data = None

# Step 2: Upload Appeal & Hospital Data
with st.container():
    st.markdown("""
    ### Upload Appeal & Hospital Data
    Upload appeal file and hospital files for processing.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Appeal File")
        uploaded_appeal = st.file_uploader(
            "Choose appeal file", 
            type=['xlsx', 'xls', 'csv'],
            key=f"appeal_upload_{st.session_state.reset_nonce}"
        )
        st.caption("Required columns: tran_id")
        
        if uploaded_appeal is not None:
            appeal_df = load_uploaded_file(uploaded_appeal)
            if appeal_df is not None:
                st.success(f"Appeal data loaded! ({len(appeal_df)} records)")
                # Show masked data for display
                display_df = mask_sensitive_data(appeal_df)
                st.dataframe(display_df.head())
                
                # Store in session state
                st.session_state.appeal_data = appeal_df
    
    with col2:
        st.subheader("🏥 Hospital Files")
        uploaded_hosp1 = st.file_uploader(
            "Choose hospital file 1", 
            type=['xlsx', 'xls', 'csv'],
            key=f"hosp_upload1_{st.session_state.reset_nonce}"
        )
        st.caption("Required columns: tran_id, cid , vstdate")
        
        uploaded_hosp2 = st.file_uploader(
            "Choose hospital file 2 (optional)", 
            type=['xlsx', 'xls', 'csv'],
            key=f"hosp_upload2_{st.session_state.reset_nonce}"
        )
        
        hosp_dfs = []
        
        if uploaded_hosp1 is not None:
            hosp1_df = load_uploaded_file(uploaded_hosp1)
            if hosp1_df is not None:
                hosp_dfs.append(hosp1_df)
                st.success(f"Hospital file 1 loaded! ({len(hosp1_df)} records)")
        
        if uploaded_hosp2 is not None:
            hosp2_df = load_uploaded_file(uploaded_hosp2)
            if hosp2_df is not None:
                hosp_dfs.append(hosp2_df)
                st.success(f"Hospital file 2 loaded! ({len(hosp2_df)} records)")
        
        if hosp_dfs:
            if len(hosp_dfs) == 1:
                combined_hosp = hosp_dfs[0]
                st.info("Using 1 hospital file")
            else:
                combined_hosp = pd.concat(hosp_dfs, ignore_index=True)
                st.info(f"Combined {len(hosp_dfs)} hospital files")
            
            # Show masked data for display
            display_df = mask_sensitive_data(combined_hosp)
            st.dataframe(display_df.head())
            
            # Store in session state
            st.session_state.hospital_data = combined_hosp

# Step 3: Processing & Results
with st.container():
    st.markdown("""
    ### Processing & Results
    Process data and generate results.
    """)
    
    # Check if data is ready
    if st.session_state.person_data is not None and st.session_state.appeal_data is not None and st.session_state.hospital_data is not None:
        
        if st.button("🚀 Process Data", key="process_data", type="primary"):
            with st.spinner("Processing data..."):
                appeal_df = st.session_state.appeal_data
                hosp_df = st.session_state.hospital_data
                person_df = st.session_state.person_data

                if 'tran_id' not in appeal_df.columns:
                    st.toast("tran_id column not found in appeal file!", icon="❌")
                elif 'tran_id' not in hosp_df.columns:
                    st.toast("tran_id column not found in hospital file!", icon="❌")
                elif 'cid' not in hosp_df.columns:
                    st.toast("cid column not found in hospital file!", icon="❌")
                elif 'cid' not in person_df.columns:
                    st.toast("cid column not found in person file!", icon="❌")
                else:
                    appeal_min = appeal_df[["tran_id"]].copy()

                    hosp_min_cols = [c for c in ["tran_id", "cid", "vstdate"] if c in hosp_df.columns]
                    hosp_min = hosp_df[hosp_min_cols].copy()
                    hosp_min = hosp_min.rename(columns={"tran_id": "tran_id_hosp"})

                    merged = pd.merge(
                        appeal_min,
                        hosp_min,
                        left_on="tran_id",
                        right_on="tran_id_hosp",
                        how="left",
                    )

                    person_min_cols = [c for c in ["cid", "hn", "ptname"] if c in person_df.columns]
                    person_min = person_df[person_min_cols].copy()

                    final_df = pd.merge(merged, person_min, on="cid", how="left")

                    if "tran_id_hosp" in final_df.columns:
                        final_df = final_df.drop(columns=["tran_id_hosp"])

                    for col in ["hn", "vstdate", "ptname"]:
                        if col not in final_df.columns:
                            final_df[col] = ""

                    result_df = final_df[["tran_id", "cid", "hn", "vstdate", "ptname"]].copy()

                    st.success(f"✅ Processing completed! ({len(result_df)} records)")

                    matched_count = len(result_df.dropna(subset=["hn", "ptname"], how="all"))
                    unmatched_count = len(result_df) - matched_count
                    st.info(f"✅ Matched successfully: {matched_count} records")
                    st.warning(f"⚠️ Unmatched: {unmatched_count} records")

                    display_df = mask_sensitive_data(result_df)
                    st.dataframe(display_df)

                    st.session_state.processed_result = result_df
    else:
        st.warning("⚠️ Please complete all steps before processing!", icon="⚠️")

# Export Section
if st.session_state.get('processed_result') is not None:
    st.markdown("---")
    st.markdown("### 📥 Export Results")
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        st.session_state.processed_result.to_excel(writer, index=False, sheet_name='E-Appeal_Result')
    
    st.download_button(
        label="📥 Download Excel Result",
        data=output.getvalue(),
        file_name=f"eappeal_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
    # Clear session state after successful export
    if st.button("🔄 Start New Process", key="new_process"):
        st.session_state.person_data = None
        st.session_state.appeal_data = None
        st.session_state.hospital_data = None
        st.session_state.processed_result = None
        st.session_state.reset_nonce += 1
        components.html("""
            <script>
                window.parent.scrollTo(0, 0);
            </script>
        """, height=0)
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <small>© 2026 E-Appeal Converter v1.2 | Built with Streamlit</small>
</div>
""", unsafe_allow_html=True)
