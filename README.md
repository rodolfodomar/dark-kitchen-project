# Dark Kitchen Data Pipeline Project

A data pipeline built with Python to extract restaurant and menu data from the iFood platform, process it, and upload it to Google Cloud Storage for further analysis in BI tools.

---

## 🚀 Key Features

-   **Extract Store Data**: Fetches a list of restaurants from a specified location using the iFood API.
-   **Process Data**: Cleans the raw store data and extracts unique store IDs for menu fetching.
-   **Extract Menu Data**: Iterates through the store IDs to fetch detailed menu information for each restaurant.
-   **Data Formatting**: Outputs data in clean `JSON` and `NDJSON` formats, ready for data warehousing (e.g., Google BigQuery).
-   **Cloud Integration**: Uploads the final data artifacts to a specified Google Cloud Storage bucket.
-   **Modular & Configurable**: Scripts are separated by concern, and credentials/parameters are managed in external configuration files.

---

## 📂 Project Structure

The project is organized into distinct directories to separate code, data, and configuration.

dark-kitchen-project/
├── .gitignore
├── config/
│   ├── gcloud-service-account.json
│   └── ifood-api-credentials.json
├── data/
│   ├── raw/
│   │   ├── raw-menus-ifood.ndjson
│   │   └── raw-stores-ifood.json
│   └── processed/
│       ├── cleaned-stores-bigquery.ndjson
│       └── processed-store-ids.json
├── dashboard/
│   └── bi-menu-engineering-analysis.pbix
├── docs/
│   └── img/
│       ├── reference-dashboard-layout.jpg
│       └── reference-data-schema.png
└── src/
├── 01-main-pipeline.py
├── 02-extract-stores.py
├── 03-process-store-ids.py
├── 04-extract-menus.py
└── utils/
└── gcs-uploader.py


---

## 🛠️ Getting Started

Follow these instructions to get a local copy of the project up and running.

### Prerequisites

-   Python 3.8+
-   `pip` (Python package installer)
-   A Google Cloud Platform account with a GCS bucket already created.
-   A Service Account with permissions to write to the GCS bucket.

### Installation

1.  **Clone the repository:**
    ```sh
    git clone <your-repository-url>
    cd dark-kitchen-project
    ```

2.  **Create and activate a virtual environment:**
    -   On macOS/Linux:
        ```sh
        python3 -m venv venv
        source venv/bin/activate
        ```
    -   On Windows:
        ```sh
        python -m venv venv
        .\venv\Scripts\activate
        ```

3.  **Install the required packages:**
    ```sh
    pip install requests tqdm google-cloud-storage
    ```

---

## ⚙️ Configuration

Before running the pipeline, you must configure your credentials. These files should be placed inside the `config/` directory.

**⚠️ Important:** Never commit the `config/` directory to Git. Ensure your `.gitignore` file contains a line with `config/` to prevent accidentally exposing your credentials.

1.  **`config/ifood-api-credentials.json`**:
    Create this file and add your iFood account and token information. It must follow this structure:
    ```json
    {
      "AUTH_TOKEN": "Bearer ...",
      "ACCOUNT_ID": "your-account-id",
      "X_IFOOD_DEVICE_ID": "your-device-id",
      "X_IFOOD_SESSION_ID": "your-session-id"
    }
    ```

2.  **`config/gcloud-service-account.json`**:
    Download the JSON key file for your Google Cloud Service Account from the GCP Console and place it in the `config/` directory with this exact name.

---

## ▶️ How to Run

The main pipeline can be executed from the `src/` directory.

1.  **Navigate to the source directory:**
    ```sh
    cd src
    ```

2.  **Run the main pipeline script:**
    ```sh
    python 01-main-pipeline.py
    ```

    -   The `RUN_EXTRACTION` flag inside `01-main-pipeline.py` controls whether the data extraction scripts (`02`, `03`, `04`) are executed. Set it to `True` to fetch new data or `False` to skip extraction and proceed directly to the upload phase (useful if you already have the data files).

---

## 🌊 Data Flow

The pipeline executes scripts in a specific order to transform data from its raw state to a processed, ready-to-upload state.

1.  `02-extract-stores.py`: Fetches raw store data from the API and saves it to `data/raw/raw-stores-ifood.json`.
2.  `03-process-store-ids.py`: Reads the raw store data and produces two files:
    -   `data/processed/cleaned-stores-bigquery.ndjson`: Cleaned store data for BI.
    -   `data/processed/processed-store-ids.json`: A list of IDs needed for the next step.
3.  `04-extract-menus.py`: Uses the store IDs to fetch detailed menu data, saving it to `data/raw/raw-menus-ifood.ndjson`.
4.  `gcs-uploader.py` (called by `main-pipeline`): Takes all generated files from `data/raw/` and `data/processed/` and uploads them to the Google Cloud Storage bucket defined in the main script.

---

## 🔮 Future Improvements

-   [ ] Containerize the application with Docker for easier deployment.
-   [ ] Implement a scheduler (e.g., Airflow, Prefect, or Google Cloud Scheduler) for automated runs.
-   [ ] Add robust error handling and retry mechanisms for API calls.
-   [ ] Integrate a logging framework for better monitoring.
-   [ ] Add unit tests for the processing and utility functions.# dark-kitchen-project
