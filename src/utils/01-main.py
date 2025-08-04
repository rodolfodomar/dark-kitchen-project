# src/01-main-pipeline.py
import glob
import os
import subprocess
import sys

# Correctly import the upload function from the 'utils' subdirectory
from utils.gcs_uploader import upload_files

# --- PIPELINE CONFIGURATION ---

# 💡 CONTROL POINT: Change to True to run the extraction scripts.
# Can be left as False since the .ndjson files have already been generated.
RUN_EXTRACTION = False 

# 1. List of extraction scripts in the correct execution order.
# Note: These are now run from the 'src' directory.
EXTRACTION_SCRIPTS = [
    "02-extract-stores.py",
    "03-process-store-ids.py",
    "04-extract-menus.py"
]

# 2. Google Cloud Storage Settings
GCS_BUCKET_NAME = 'menu_engineering_rodolfo'
# Updated path to the configuration folder
SERVICE_ACCOUNT_KEY_FILE = "../config/gcloud-service-account.json"

def execute_extraction_pipeline():
    """
    Executes each script from the EXTRACTION_SCRIPTS list in sequence.
    Shows progress and stops execution if any script fails.
    """
    print("--- 🚀 STARTING DATA EXTRACTION PHASE ---")
    for i, script in enumerate(EXTRACTION_SCRIPTS):
        print(f"\n[Step {i+1}/{len(EXTRACTION_SCRIPTS)}] Executing: {script}...")
        try:
            result = subprocess.run(
                [sys.executable, script],
                check=True, 
                capture_output=True, 
                text=True,
                encoding='utf-8'
            )
            print(f"✔️  '{script}' executed successfully.")
        except FileNotFoundError:
            print(f"❌ ERROR: The script '{script}' was not found. Check the filename.")
            return False
        except subprocess.CalledProcessError as e:
            print(f"❌ ERROR executing '{script}'. The script exited with an error.")
            print("--- ERROR OUTPUT ---")
            print(e.stderr)
            print("--------------------")
            return False
            
    print("\n✅ Data extraction phase completed successfully.")
    return True

def collect_output_files():
    """
    Collects all generated .json and .ndjson files from the 'data' directory,
    excluding the GCS key file.
    """
    print("\n--- 🔎 COLLECTING GENERATED JSON AND NDJSON FILES ---")
    
    # Search for files in their new structured directories
    raw_files = glob.glob('../data/raw/*.json') + glob.glob('../data/raw/*.ndjson')
    processed_files = glob.glob('../data/processed/*.json') + glob.glob('../data/processed/*.ndjson')
    
    all_files_to_upload = raw_files + processed_files
        
    if all_files_to_upload:
        # Get just the filenames for cleaner printing
        filenames = [os.path.basename(f) for f in all_files_to_upload]
        print(f"✔️ Files found: {', '.join(filenames)}")
    else:
        print("⚠️ No .json or .ndjson files found in 'data' directory.")
        
    return all_files_to_upload

if __name__ == "__main__":
    print("==============================================")
    print("====== STARTING IFOOD DATA PIPELINE ======")
    print("==============================================")

    if RUN_EXTRACTION:
        success = execute_extraction_pipeline()
        if not success:
            print("\nPipeline interrupted due to an error in the extraction phase.")
            sys.exit(1)
    else:
        print("\n[INFO] Data extraction phase is turned OFF (RUN_EXTRACTION=False).")

    files_to_upload = collect_output_files()
    
    if files_to_upload:
        upload_files(
            bucket_name=GCS_BUCKET_NAME,
            key_file_path=SERVICE_ACCOUNT_KEY_FILE,
            files_to_upload=files_to_upload
        )
    else:
        print("\nNo files to upload. Ending the pipeline.")

    print("\n==============================================")
    print("======== PIPELINE FINISHED SUCCESSFULLY ========")
    print("==============================================")