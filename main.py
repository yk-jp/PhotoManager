import os
import datetime
import threading
from concurrent.futures import ThreadPoolExecutor
from auth import get_drive_service
from utils import parse_date, get_file_info

# Global cache for folder IDs to reduce API calls
FOLDER_ID_CACHE = {}
# Lock for thread-safe folder operations
FOLDER_LOCK = threading.RLock()
# Thread-local storage for service instances
thread_local = threading.local()

def get_thread_service():
    """Returns a thread-specific service instance or creates one if not existing."""
    if not hasattr(thread_local, "service"):
        # We need to get a new service for each thread
        thread_local.service = get_drive_service()
    return thread_local.service

def find_folder(service, folder_name, parent_id='root'):
    """Finds a folder by name and parent ID. Uses cache and handles locking."""
    cache_key = f"{parent_id}:{folder_name}"
    
    with FOLDER_LOCK:
        if cache_key in FOLDER_ID_CACHE:
            return FOLDER_ID_CACHE[cache_key]

    # Call API without holding the lock to avoid blocking other threads
    query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and '{parent_id}' in parents and trashed = false"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get('files', [])
    
    if not files:
        return None
    
    folder_id = files[0]['id']
    with FOLDER_LOCK:
        FOLDER_ID_CACHE[cache_key] = folder_id
    return folder_id

def create_folder(service, folder_name, parent_id='root'):
    """Creates a folder if it doesn't exist and returns its ID."""
    # 1. Fast path: check if we already have it in cache or can find it
    folder_id = find_folder(service, folder_name, parent_id)
    if folder_id:
        return folder_id

    # 2. Slow path: folder might not exist, need to create it
    # We use the lock around the actual creation to avoid race conditions
    with FOLDER_LOCK:
        # Double-check search under lock to be absolutely sure
        folder_id = find_folder(service, folder_name, parent_id)
        if folder_id:
            return folder_id

        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder',
            'parents': [parent_id]
        }
        # Holding the lock during create is acceptable here as it's the "slow path"
        # and we want to ensure only one thread creates this specific folder.
        folder = service.files().create(body=file_metadata, fields='id').execute()
        folder_id = folder.get('id')
        print(f"Created folder: {folder_name} (ID: {folder_id})")
        
        # Cache the newly created folder ID
        cache_key = f"{parent_id}:{folder_name}"
        FOLDER_ID_CACHE[cache_key] = folder_id
        
        return folder_id

def get_unique_name(service, name, parent_id):
    """Checks if a file with the given name exists in the folder and returns a unique name."""
    query = f"name = '{name}' and '{parent_id}' in parents and trashed = false"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get('files', [])
    
    if not files:
        return name

    # If file exists, try adding a counter
    base_name, extension = os.path.splitext(name)
    counter = 1
    while True:
        new_name = f"{base_name}_{counter}{extension}"
        query = f"name = '{new_name}' and '{parent_id}' in parents and trashed = false"
        results = service.files().list(q=query, fields="files(id, name)").execute()
        if not results.get('files', []):
            return new_name
        counter += 1

def process_file(file, photo_folder_id):
    """Processes a single file: parses date, creates folders, and moves file."""
    # Each thread gets its own service instance
    service = get_thread_service()
    file_id = file['id']
    file_name = file['name']
    
    dt = parse_date(file)
    if not dt:
        print(f"Skipping {file_name}: Could not parse time.")
        return

    year, month, day, new_name = get_file_info(
        dt, 
        file_name, 
        file.get('fileExtension')
    )

    # 3. Create folder structure
    year_id = create_folder(service, year, photo_folder_id)
    month_id = create_folder(service, month, year_id)
    day_id = create_folder(service, day, month_id)

    # 4. Handle duplicates
    final_name = get_unique_name(service, new_name, day_id)
    
    if final_name != new_name:
        print(f"Organizing {file_name} -> {year}/{month}/{day}/{final_name} (Renamed from {new_name})")
    else:
        print(f"Organizing {file_name} -> {year}/{month}/{day}/{final_name}")

    # 5. Move and rename the file
    file_metadata = {
        'name': final_name
    }
    
    service.files().update(
        fileId=file_id,
        body=file_metadata,
        addParents=day_id,
        removeParents=photo_folder_id,
        fields='id, parents'
    ).execute()

def organize_photos():
    # Initial authentication to get tokens if needed
    service = get_drive_service()
    if not service:
        return

    # 1. Find the "photo" folder
    photo_folder_id = find_folder(service, 'photo')
    if not photo_folder_id:
        print("Error: Could not find 'photo' folder in root.")
        return

    print(f"Found 'photo' folder (ID: {photo_folder_id})")

    # 2. List all files in the "photo" folder with pagination
    files = []
    page_token = None
    while True:
        query = f"'{photo_folder_id}' in parents and trashed = false and mimeType != 'application/vnd.google-apps.folder'"
        results = service.files().list(
            q=query, 
            fields="nextPageToken, files(id, name, createdTime, imageMediaMetadata, videoMediaMetadata, fileExtension)",
            pageToken=page_token
        ).execute()
        files.extend(results.get('files', []))
        page_token = results.get('nextPageToken')
        if not page_token:
            break

    if not files:
        print("No files found in 'photo' folder.")
        return

    # Use ThreadPoolExecutor for concurrent processing
    # Max 10 workers to avoid heavy rate limiting
    print(f"Starting organization of {len(files)} files with concurrency...")
    with ThreadPoolExecutor(max_workers=10) as executor:
        for file in files:
            executor.submit(process_file, file, photo_folder_id)

    print("Organization complete!")

if __name__ == '__main__':
    organize_photos()
