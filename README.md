# PhotoManager

A Python tool to organize photos in a Google Drive folder named "photo" by Year/Month/Day.

## Setup Instructions

1.  **Enable Google Drive API**:
    - Go to the [Google Cloud Console](https://console.cloud.google.com/).
    - Create a new project.
    - Enable the "Google Drive API".
    - Go to "Credentials" -> "Create Credentials" -> "OAuth client ID".
    - Select "Desktop app" as the application type.
    - Copy the `Client ID` and `Client Secret` and add them to a `.env` file in this directory.
    - Use `.env.example` as a template.

2.  **Install Dependencies**:
    Create and activate a virtual environment (optional but recommended):
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```
    Install required libraries:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the script**:
    ```bash
    python main.py
    ```
    - On the first run, a browser window will open for you to authorize access to your Google Drive.
    - A `token.json` file will be created to save your login for future use.

## Folder Structure
The script will organize files inside your `photo` folder like this:
`photo/2025/03/22/123045.jpg`
- Year: `2025`
- Month: `03` (padded)
- Day: `22` (unpadded, e.g., `1`, `2`, `10`)
- Image Name: Time of capture (`HHMMSS.ext`)
- **Duplicates**: If multiple files have the same capture time, a counter is added (e.g., `123045_1.jpg`).
