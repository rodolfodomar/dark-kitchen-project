# src/utils/gcs-uploader.py
import os

from google.api_core import exceptions
from google.cloud import storage
from tqdm import tqdm


def upload_files(bucket_name: str, key_file_path: str, files_to_upload: list):
    """
    Uploads a list of files to a Google Cloud Storage bucket.

    Args:
        bucket_name (str): The name of the GCS bucket.
        key_file_path (str): The path to the service account key file.
        files_to_upload (list): A list of local file paths to be uploaded.
    """
    print("\n☁️  Starting the upload process to Google Cloud Storage...")

    if not os.path.exists(key_file_path):
        print(f"❌ CRITICAL ERROR: Key file '{key_file_path}' not found.")
        return

    try:
        storage_client = storage.Client.from_service_account_json(key_file_path)
        bucket = storage_client.get_bucket(bucket_name)
    except exceptions.NotFound:
        print(f"❌ ERROR: Bucket '{bucket_name}' not found. Please check the name.")
        return
    except Exception as e:
        print(f"❌ ERROR during authentication or connection: {e}")
        return

    print(f"✔️ Connected to bucket '{bucket_name}'.")
    
    # Using tqdm to create a progress bar for file uploads
    for file_path in tqdm(files_to_upload, desc="Upload Progress"):
        file_name = os.path.basename(file_path)
        blob = bucket.blob(file_name)  # Sets the destination filename in GCS

        try:
            blob.upload_from_filename(file_path)
        except Exception as e:
            print(f"\n❌ Failed to upload '{file_name}'. Error: {e}")

    print("\n🎉 Upload process finished successfully.")