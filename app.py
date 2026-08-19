import streamlit as st
import pandas as pd

# Set up the web page title
st.set_page_config(page_title="Samplesheet Generator", layout="centered")
st.title("🧬 Samplesheet TSV Generator")
st.write("Upload your metadata CSV file to generate your pipeline paths.")

# 1. Base Directory Input Variable
default_dir = "/../"
base_dir = st.text_input(
    "📂 Base Directory Path:", 
    value=default_dir,
    help="Change this path to match your current cluster project folder structure."
)

# 2. File Uploader Component
uploaded_file = st.file_uploader("Choose your metadata file (CSV)", type=["csv", "tsv", "txt"])

if uploaded_file is not None:
    try:
        # 3. Let the user choose or auto-detect the separator
        separator = st.radio("Select the column separator in your file:", [";", ",", "\\t (Tab)"], index=0)
        actual_sep = ";" if separator == ";" else ("," if separator == "," else "\t")
        
        # Read the uploaded file
        metadata = pd.read_csv(uploaded_file, sep=actual_sep, engine='python')
        
        st.success("File uploaded successfully!")
        
        # 4. Column Selection Check
        st.subheader("Select Column for Sample Names")
        possible_names = ["Sample Name", "Sample_Name", "sample_name", "SampleID", "Sample ID"]
        default_index = 0
        
        for idx, col in enumerate(metadata.columns):
            if col.strip() in possible_names:
                default_index = idx
                break
                
        target_column = st.selectbox("Which column contains the Sample IDs?", metadata.columns, index=default_index)
        
        # Show a quick preview of the uploaded data
        st.write("Data Preview:", metadata.head(3))
        
        # 5. Generate the TSV data dynamically using the variable base_dir
        samplesheet_data = []
        for sample_id in metadata[target_column].dropna().unique():
            sample_id_str = str(sample_id).strip()
            
            # Removes trailing slash if user accidentially adds one to prevent double slashes //
            clean_base = base_dir.rstrip("/")
            
            r1_path = f"{clean_base}/{sample_id_str}/{sample_id_str}_1.fastq.gz"
            r2_path = f"{clean_base}/{sample_id_str}/{sample_id_str}_2.fastq.gz"
            
            samplesheet_data.append({
                "sample_id": sample_id_str,
                "forward_read": r1_path,
                "reverse_read": r2_path
            })
            
        df_out = pd.DataFrame(samplesheet_data)
        
        # Show the generated output preview
        st.subheader("Preview of Generated Samplesheet")
        st.dataframe(df_out.head(5))
        
        # 6. Convert to TSV string for downloading
        tsv_output = df_out.to_csv(sep="\t", index=False).encode('utf-8')
        
        # Download Button Component
        st.download_button(
            label="📥 Download samplesheet.tsv",
            data=tsv_output,
            file_name="samplesheet.tsv",
            mime="text/tab-separated-values"
        )
        
    except Exception as e:
        st.error(f"An error occurred while processing the file: {e}")
