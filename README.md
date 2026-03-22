# PhotoManager

A Python tool to organize photos in a Google Drive folder named "photo" by Year/Month/Day.

## Workflow

The diagram below is [Mermaid](https://mermaid.js.org/). It renders on **GitHub** and GitLab. In **Cursor / VS Code**, the built-in Markdown preview often shows Mermaid as plain code; install an extension such as [Markdown Preview Mermaid Support](https://marketplace.visualstudio.com/items?itemName=bierner.markdown-mermaid) or view the file on GitHub.

```mermaid
flowchart TB
    subgraph entry["Program entry"]
        A[python main.py] --> B[organize_photos]
    end

    subgraph auth["Authentication: get_drive_service"]
        B --> C{token.json exists?}
        C -->|yes| D[Load credentials]
        C -->|no| E{creds valid?}
        D --> E
        E -->|expired, has refresh| F[Refresh token]
        E -->|missing or invalid| G{Google OAuth env vars set?}
        G -->|no| H[Print error, return None]
        G -->|yes| I[OAuth: run_local_server]
        I --> J[Write token.json]
        F --> K[build drive v3 API client]
        J --> K
        E -->|valid| K
    end

    B --> L{service OK?}
    L -->|no| End1([Exit])
    L -->|yes| M[find_folder photo at root]

    M --> N{photo folder found?}
    N -->|no| O[Print error, exit]
    N -->|yes| P[List files in photo, paginated, skip folders]

    P --> Q{Any files?}
    Q -->|no| R[Print no files, exit]
    Q -->|yes| S[ThreadPoolExecutor 10 workers]

    subgraph perfile["Per file: process_file"]
        T[get_thread_service] --> U[parse_date: EXIF or createdTime]
        U --> V{Date OK?}
        V -->|no| W[Skip file, log]
        V -->|yes| X[get_file_info: year, month, day, new name]
        X --> Y[create_folder year, month, day under photo]
        Y --> Z[get_unique_name in day folder]
        Z --> AA[Drive files.update: rename and move]
    end

    S --> T
    AA --> AB[Organization complete]

```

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
