# GEMINI.md

## Project Overview
**PhotoManager** is a Python-based utility designed to automatically organize images within a specific Google Drive folder (named "photo"). It categorizes photos into a hierarchical folder structure based on their capture date (Year/Month/Day) and renames them using their capture time.

### Architecture & Technologies
- **Language:** Python 3
- **APIs:** Google Drive API v3
- **Authentication:** OAuth 2.0 (using `google-auth-oauthlib`)
- **Metadata Extraction:** Utilizes Google Drive's `imageMediaMetadata` for capture time, falling back to `createdTime` if necessary.

## Building and Running

### Prerequisites
- Python 3.x installed.
- A `.env` file containing Google Drive API credentials.
  - See `.env.example` for the required environment variables.
  - **Important:** Keep `.env` and `token.json` private. They are listed in `.gitignore` and `.geminiignore` to prevent accidental commits or leaking to Gemini CLI.

### Commands
- **Install Dependencies:**
  ```bash
  pip install -r requirements.txt
  ```
- **Run Organization:**
  ```bash
  python main.py
  ```

## Development Conventions

### Project Structure
- `main.py`: Entry point. Contains the logic for listing files, creating folders, and moving/renaming files.
- `auth.py`: Modularized authentication logic. Handles token generation and refresh.
- `utils.py`: Utility functions for date parsing and filename generation.
- `test_main.py`: Unit tests for utility functions.
- `requirements.txt`: Manages library dependencies.
- `token.json`: (Generated) Stores user session tokens for subsequent runs.

### Coding Style
- **Surgical Metadata Retrieval:** The script requests only specific fields (`imageMediaMetadata`, `createdTime`, `fileExtension`) to minimize API overhead.
- **Error Handling:** Gracefully skips files with unparsable metadata.
- **Folder Management:** Idempotent folder creation—checks for existence before creating new directories.

### Organization Logic
- **Year:** 4-digit year (e.g., `2026`).
- **Month:** 2-digit padded month (e.g., `01`, `12`).
- **Day:** Unpadded day (e.g., `1`, `2`, `22`).
- **Filename:** Renamed to `HHMMSS.ext` based on capture time.
