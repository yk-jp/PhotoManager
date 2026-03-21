import os
import datetime
from auth import get_drive_service
from utils import parse_date, get_file_info

def find_folder(service, folder_name, parent_id='root'):
    """Finds a folder by name and parent ID."""
    query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and '{parent_id}' in parents and trashed = false"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get('files', [])
    if not files:
        return None
    return files[0]['id']

def create_folder(service, folder_name, parent_id='root'):
    """Creates a folder if it doesn't exist and returns its ID."""
    folder_id = find_folder(service, folder_name, parent_id)
    if folder_id:
        return folder_id

    file_metadata = {
        'name': folder_name,
        'mimeType': 'application/vnd.google-apps.folder',
        'parents': [parent_id]
    }
    folder = service.files().create(body=file_metadata, fields='id').execute()
    print(f"Created folder: {folder_name} (ID: {folder.get('id')})")
    return folder.get('id')

def organize_photos():
    service = get_drive_service()
    if not service:
        return

    # 1. Find the "photo" folder
    photo_folder_id = find_folder(service, 'photo')
    if not photo_folder_id:
        print("Error: Could not find 'photo' folder in root.")
        return

    print(f"Found 'photo' folder (ID: {photo_folder_id})")

    # 2. List all files in the "photo" folder
    query = f"'{photo_folder_id}' in parents and trashed = false and mimeType != 'application/vnd.google-apps.folder'"
    results = service.files().list(
        q=query, 
        fields="nextPageToken, files(id, name, createdTime, imageMediaMetadata, fileExtension)"
    ).execute()
    files = results.get('files', [])

    if not files:
        print("No files found in 'photo' folder.")
        return

    for file in files:
        file_id = file['id']
        file_name = file['name']
        
        dt = parse_date(file)
        if not dt:
            print(f"Skipping {file_name}: Could not parse time.")
            continue

        year, month, day, new_name = get_file_info(
            dt, 
            file_name, 
            file.get('fileExtension')
        )

        print(f"Organizing {file_name} -> {year}/{month}/{day}/{new_name}")

        # 3. Create folder structure
        year_id = create_folder(service, year, photo_folder_id)
        month_id = create_folder(service, month, year_id)
        day_id = create_folder(service, day, month_id)

        # 4. Move and rename the file
        # To move, we need to add the new parent and remove the old one
        file_metadata = {
            'name': new_name
        }
        
        # Move the file to the new folder and rename it
        service.files().update(
            fileId=file_id,
            body=file_metadata,
            addParents=day_id,
            removeParents=photo_folder_id,
            fields='id, parents'
        ).execute()

    print("Organization complete!")

if __name__ == '__main__':
    organize_photos()
