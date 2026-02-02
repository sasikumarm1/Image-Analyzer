import streamlit as st
import os
import json
import pandas as pd
from io import BytesIO
from PIL import Image
from pathlib import Path
from analyze_product import extract_technical_metadata

st.set_page_config(
    page_title="Image Analyzer",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- PREMIUM UI CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Outfit:wght@300;400;600;700&display=swap');

    /* Default Theme (Adaptive) */
    :root {
        --accent-purple: linear-gradient(135deg, #6366f1, #a855f7);
        --accent-orange: linear-gradient(135deg, #f97316, #fb923c);
        --accent-green: linear-gradient(135deg, #10b981, #34d399);
        --glass-blur: blur(12px);
    }

    @media (prefers-color-scheme: dark) {
        :root {
            --bg-color: #0d0e12;
            --card-bg: rgba(25, 27, 34, 0.7);
            --text-primary: #ffffff;
            --text-secondary: #94a3b8;
            --border-color: rgba(255, 255, 255, 0.1);
        }
    }

    @media (prefers-color-scheme: light) {
        :root {
            --bg-color: #f8fafc;
            --card-bg: rgba(255, 255, 255, 0.8);
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --border-color: rgba(0, 0, 0, 0.08);
        }
    }

    .main { background-color: var(--bg-color) !important; color: var(--text-primary) !important; }
    
    /* Header Styling */
    .header-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1.5rem 0;
        margin-bottom: 2rem;
    }
    .header-title {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .header-title h1 {
        font-family: 'Outfit', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        color: var(--text-primary);
    }
    .header-subtitle {
        font-size: 0.85rem;
        color: var(--text-secondary);
        margin-top: -4px;
    }

    /* Container Styling */
    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: var(--card-bg) !important;
        backdrop-filter: var(--glass-blur) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 20px !important;
        padding: 1.5rem !important;
        margin-bottom: 1.5rem !important;
    }

    .step-badge {
        background: #3b82f6;
        color: white;
        padding: 2px 10px;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-right: 12px;
    }

    /* Table Styling Overrides */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border-color);
        border-radius: 12px;
        overflow: hidden;
    }

    /* Tabs Override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(128, 128, 128, 0.1) !important;
        padding: 6px;
        border-radius: 14px;
        width: fit-content;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        background-color: transparent !important;
        border-radius: 10px;
        border: none;
        color: var(--text-secondary) !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        padding: 0 20px;
    }
    .stTabs [aria-selected="true"] {
        background: var(--accent-orange) !important;
        color: white !important;
    }

    /* Status Badge */
    .status-badge {
        background: rgba(16, 185, 129, 0.15);
        color: #10b981;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        border: 1px solid rgba(16, 185, 129, 0.3);
        font-weight: 600;
        margin-bottom: 1rem;
    }

    /* Button Styling */
    .stButton>button {
        border-radius: 12px;
        font-weight: 600 !important;
        transition: all 0.2s;
    }
    .primary-btn button {
        background: var(--accent-purple) !important;
        border: none !important;
        color: white !important;
    }
    .download-btn button {
        background: #3b82f6 !important;
        color: white !important;
        border: none !important;
    }

    /* Metadata Gallery Item */
    .metadata-item {
        display: flex;
        justify-content: space-between;
        padding: 10px 0;
        border-bottom: 1px solid var(--border-color);
    }
    .metadata-label {
        color: var(--text-secondary);
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .metadata-value {
        font-weight: 600;
        color: var(--text-primary);
    }

</style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown(f"""
<div class="header-container">
    <div class="header-title">
        <div style="background: var(--accent-purple); padding: 8px; border-radius: 10px;">🖼️</div>
        <div>
            <h1>Image Analyzer</h1>
            <div class="header-subtitle">Metadata Extraction</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
if 'batch_results' not in st.session_state: st.session_state.batch_results = None
if 'is_processing' not in st.session_state: st.session_state.is_processing = False
if 'processing_df' not in st.session_state: st.session_state.processing_df = None
if 'excel_img_idx' not in st.session_state: st.session_state.excel_img_idx = 0

# --- MAIN TABS ---
tab_extract, tab_preview = st.tabs(["📊 Excel Extractor", "📋 Batch Extraction Preview"])

with tab_extract:
    # --- SECTION 1: EXCEL INPUT ---
    with st.container(border=True):
        st.markdown('<h4><span class="step-badge">1</span> Data Source</h4>', unsafe_allow_html=True)
        st.caption("Upload Excel file with image paths for batch processing")
        
        excel_file = st.file_uploader("Upload Excel File", type=["xlsx", "xls"], label_visibility="collapsed")
        
        if excel_file:
            df_temp = pd.read_excel(excel_file)
            # Auto-detect column
            default_idx = 0
            for i, col in enumerate(df_temp.columns):
                if any(key in col.lower() for key in ["path", "image", "file", "url"]):
                    default_idx = i
                    break
            
            st.markdown('<div style="margin-top: 20px;">', unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            with col_a:
                # Auto-detect SKU col
                sku_default = 0
                for i, col in enumerate(df_temp.columns):
                    if any(key in col.lower() for key in ["sku", "id", "code"]):
                        sku_default = i
                        break
                target_sku_col = st.selectbox("Select SKU ID column:", df_temp.columns, index=sku_default)
            with col_b:
                target_col = st.selectbox("Select Image Path column:", df_temp.columns, index=default_idx)
            
            # Duplicate Check logic
            has_duplicates = False
            dup_errors = []
            
            if df_temp[target_sku_col].duplicated().any():
                has_duplicates = True
                dup_skus = df_temp[df_temp[target_sku_col].duplicated()][target_sku_col].unique()
                dup_errors.append(f"Duplicate SKU IDs found: {', '.join(map(str, dup_skus[:5]))}{'...' if len(dup_skus) > 5 else ''}")
            
            if df_temp[target_col].duplicated().any():
                has_duplicates = True
                dup_paths = df_temp[df_temp[target_col].duplicated()][target_col].unique()
                dup_errors.append(f"Duplicate Image Paths found: {', '.join(map(str, dup_paths[:5]))}{'...' if len(dup_paths) > 5 else ''}")

            if has_duplicates:
                for err in dup_errors:
                    st.error(f"⚠️ {err}")
                st.warning("Please resolve duplicates in your Excel file before proceeding.")

            # Path Verification
            preview_rows = []
            valid_exts = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff')
            for _, row in df_temp.head(3).iterrows():
                p_val = str(row[target_col]).strip().replace('\u202a', '').replace('\u202b', '').replace('\u202c', '').replace('\u202d', '').replace('\u202e', '')
                p_path = Path(p_val.replace('/', '\\'))
                is_img = p_path.suffix.lower() in valid_exts
                exists = "✅ Found" if p_path.exists() else "❌ Not Found"
                if p_path.exists() and not is_img:
                    exists = "⚠️ Not an Image"
                preview_rows.append({"SKU": row[target_sku_col], "Path": p_val, "Status": exists})
            
            st.dataframe(pd.DataFrame(preview_rows), width="stretch")
            
            btn_col1, btn_col2 = st.columns([1, 4])
            with btn_col1:
                if st.button("🔄 Reset", key="reset_extract"):
                    st.session_state.batch_results = None
                    st.rerun()
            with btn_col2:
                st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
                if st.button("🚀 Run Extraction for All Rows") and not st.session_state.is_processing:
                    new_cols = ["SKU ID", "File Name", "Dimensions", "Resolution", "DPI", "File Size", "Format", "Color Mode", "Background", "Watermark", "Status"]
                    for col in new_cols:
                        if col not in df_temp.columns: df_temp[col] = "N/A"
                    
                    st.session_state.processing_df = df_temp
                    st.session_state.is_processing = True
                    st.rerun()

            # --- EXTRACTION PROCESS ---
            if st.session_state.is_processing and st.session_state.processing_df is not None:
                df_work = st.session_state.processing_df
                progress_bar = st.progress(0)
                live_preview = st.empty()
                
                for idx, row in df_work.iterrows():
                    # Skip if already processed in this run (optional safety)
                    if df_work.at[idx, "Status"] == "Extraction Complete!":
                        continue

                    path_raw = str(row[target_col]).strip().replace('\u202a', '').replace('\u202b', '').replace('\u202c', '').replace('\u202d', '').replace('\u202e', '')
                    path_obj = Path(path_raw.replace('/', '\\'))
                    progress_bar.progress((idx + 1) / len(df_work))
                    
                    full_path = str(path_obj.absolute())
                    sku_val = row[target_sku_col]
                    
                    if path_obj.exists():
                        m = extract_technical_metadata(full_path)
                        # Explicitly map SKU ID and Metadata
                        df_work.at[idx, "SKU ID"] = sku_val
                        df_work.at[idx, "File Name"] = m.get("image_name", path_obj.name)
                        df_work.at[idx, "Dimensions"] = f"{m.get('width')}x{m.get('height')}"
                        df_work.at[idx, "Resolution"] = m.get("resolution")
                        df_work.at[idx, "DPI"] = m.get("dpi")
                        df_work.at[idx, "File Size"] = m.get("size")
                        df_work.at[idx, "Format"] = m.get("format")
                        df_work.at[idx, "Color Mode"] = m.get("color_mode")
                        df_work.at[idx, "Background"] = m.get("background")
                        df_work.at[idx, "Watermark"] = m.get("watermark")
                        df_work.at[idx, "Status"] = m.get("status")
                        df_work.at[idx, "_local_path"] = full_path
                        
                        # Update Live Preview
                        if m.get('status') == "Extraction Complete!":
                            with live_preview.container(border=True):
                                lp_col1, lp_col2 = st.columns([1, 2])
                                with lp_col1:
                                    try:
                                        st.image(full_path, width="stretch", caption=f"Extracting: {path_obj.name}")
                                    except Exception as e:
                                        st.error("Preview unavailable")
                                with lp_col2:
                                    st.markdown(f"**SKU:** {row[target_sku_col]}")
                                    st.markdown(f"**Color:** {m.get('color_mode')} | **BG:** {m.get('background')} | **WM:** {m.get('watermark')}")
                                    st.markdown(f"**Size:** {m.get('size')} ({m.get('width')}x{m.get('height')})")
                        else:
                            with live_preview.container(border=True):
                                st.warning(f"Skipping Preview: {m.get('status')} - {path_obj.name}")
                    else:
                        df_work.at[idx, "Status"] = f"Error: Path not found"
                
                st.session_state.batch_results = df_work
                st.session_state.is_processing = False
                st.session_state.processing_df = None
                st.success(f"Processing Complete!")
                st.rerun()

            elif st.session_state.batch_results is not None:
                st.markdown('<div class="status-badge">✅ Extraction Complete! Success.</div>', unsafe_allow_html=True)
                st.info("Results are ready in the **Batch Extraction Preview** tab.")
            st.markdown('</div>', unsafe_allow_html=True)


with tab_preview:
    if st.session_state.batch_results is not None:
        # Results Header
        res_col1, res_col2 = st.columns([1, 1], vertical_alignment="center")
        with res_col1:
            st.markdown('<h3>✅ Final Processed Results</h3>', unsafe_allow_html=True)
            st.caption(f"{len(st.session_state.batch_results)} images processed successfully")
        with res_col2:
            h_col1, h_col2 = st.columns([3, 1], vertical_alignment="center")
            with h_col1:
                # Prepare export with explicit column order for clarity
                df_out = st.session_state.batch_results.drop(columns=["_local_path"], errors="ignore")
                
                # Define desired column order (SKU ID and File Name first for easy verification)
                desired_cols = ["SKU ID", "File Name", "Dimensions", "Resolution", "DPI", 
                               "File Size", "Format", "Color Mode", "Background", "Watermark", "Status"]
                # Reorder columns, keeping any extras at the end
                existing_cols = [c for c in desired_cols if c in df_out.columns]
                other_cols = [c for c in df_out.columns if c not in desired_cols]
                df_out = df_out[existing_cols + other_cols]
                
                ex_buf = BytesIO()
                with pd.ExcelWriter(ex_buf, engine='openpyxl') as writer:
                    df_out.to_excel(writer, index=False)
                st.download_button("📥 Download Excel Report", ex_buf.getvalue(), "processed_metadata.xlsx", width="stretch")
            with h_col2:
                if st.button("🔄 Reset"):
                    st.session_state.batch_results = None
                    st.rerun()

        # Dataframe View
        st.dataframe(df_out, width="stretch")

        # --- GALLERY CARD ---
        with st.container(border=True):
            st.markdown('<h4>📦 Processed Image Gallery</h4>', unsafe_allow_html=True)
            st.caption("View detailed extraction results for each image")
            
            df_valid = st.session_state.batch_results[st.session_state.batch_results["Status"] == "Extraction Complete!"]
            if not df_valid.empty:
                if st.session_state.excel_img_idx >= len(df_valid): st.session_state.excel_img_idx = 0
                item = df_valid.iloc[st.session_state.excel_img_idx]
                
                p_col1, p_col2 = st.columns([1, 1], gap="large")
                with p_col1:
                    st.markdown('<p style="color:var(--text-secondary); font-size:0.85rem;">🎨 Product Image</p>', unsafe_allow_html=True)
                    try:
                        st.image(item["_local_path"], width="stretch")
                    except Exception as e:
                        st.error("Image display error")
                    
                    # Gallery Nav
                    g_col1, g_col2, g_col3 = st.columns([1, 2, 1], vertical_alignment="center")
                    with g_col1:
                        if st.button("❮ Previous", key="g_prev", width="stretch"):
                            st.session_state.excel_img_idx = (st.session_state.excel_img_idx - 1) % len(df_valid)
                            st.rerun()
                    with g_col2:
                        st.markdown(f'<p style="text-align: center; margin: 0; font-size: 0.9rem;">Row <strong>{st.session_state.excel_img_idx+1}</strong> of {len(df_valid)}</p>', unsafe_allow_html=True)
                    with g_col3:
                        if st.button("Next ❯", key="g_next", width="stretch"):
                            st.session_state.excel_img_idx = (st.session_state.excel_img_idx + 1) % len(df_valid)
                            st.rerun()
                
                with p_col2:
                    st.markdown('<p style="color:var(--text-secondary); font-size:0.85rem;">🎯 Extraction Results</p>', unsafe_allow_html=True)
                    st.markdown('<div class="status-badge">✅ Extraction Complete!</div>', unsafe_allow_html=True)
                    
                    fields = [
                        ("🆔 SKU ID", item["SKU ID"]),
                        ("📄 File Name", item["File Name"]),
                        ("📐 Dimensions", item["Dimensions"]),
                        ("🖼️ Resolution", item["Resolution"]),
                        ("🎯 DPI", item["DPI"]),
                        ("💾 File Size", item["File Size"]),
                        ("🎞️ Format", item["Format"]),
                        ("🎨 Color Mode", item["Color Mode"]),
                    ]
                    
                    st.markdown('<div style="margin-top:20px;">', unsafe_allow_html=True)
                    
                    for label, val in fields:
                        st.markdown(f"""
                        <div class="metadata-item">
                            <span class="metadata-label">{label}</span>
                            <span class="metadata-value">{val}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # Editable Fields Helper
                    def render_editable_field(label_icon, field_name, options):
                        real_idx = item.name
                        current_val = item[field_name]
                        if current_val not in options:
                            options = [current_val] + [o for o in options if o != current_val]
                        
                        st.markdown(f"""
                        <div class="metadata-item" style="align-items: center; padding: 5px 0;">
                            <span class="metadata-label">{label_icon} {field_name}</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        new_val = st.radio(
                            f"Edit {field_name}",
                            options,
                            index=options.index(current_val),
                            key=f"edit_{field_name}_{real_idx}",
                            label_visibility="collapsed",
                            horizontal=True
                        )
                        
                        if new_val != current_val:
                            st.session_state.batch_results.at[real_idx, field_name] = new_val
                            st.rerun()

                    render_editable_field("🖼️", "Background", ["Yes", "No", "N/A"])
                    render_editable_field("🏷️", "Watermark", ["Yes", "No", "N/A"])

                    st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Run an extraction in the first tab to see the preview here.")

st.caption("🚀 Image Analyzer • Secure & Local Metadata Extraction")
