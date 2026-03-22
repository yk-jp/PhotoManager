import datetime
import os

def parse_date(file_metadata):
    """Parses the capture time from Google Drive file metadata (photos and videos)."""
    # Try image metadata first
    created_time_str = file_metadata.get('imageMediaMetadata', {}).get('time')
    
    # If not found, use createdTime (common for videos and files without EXIF)
    if not created_time_str:
        created_time_str = file_metadata.get('createdTime')
    
    if not created_time_str:
        return None

    # Parse time: YYYY:MM:DD HH:MM:SS or YYYY-MM-DDTHH:MM:SS.mmmZ
    try:
        if 'T' in created_time_str:
            # ISO 8601 format: 2025-03-22T12:30:45.000Z
            return datetime.datetime.strptime(created_time_str[:19], '%Y-%m-%dT%H:%M:%S')
        else:
            # EXIF format: 2025:03:22 12:30:45
            return datetime.datetime.strptime(created_time_str, '%Y:%m:%d %H:%M:%S')
    except ValueError:
        return None

def get_file_info(dt, original_name, extension=None):
    """Returns the organized folder structure and new filename."""
    year = dt.strftime('%Y')
    month = dt.strftime('%m')
    day = dt.strftime('%-d').lstrip('0') # Ensure no leading zero for day
    if not day: day = '0' # Should not happen with %d but being safe
    
    new_name = dt.strftime('%H%M%S')
    if extension:
        new_name = f"{new_name}.{extension}"
    else:
        _, ext = os.path.splitext(original_name)
        new_name = f"{new_name}{ext}"
    
    return year, month, day, new_name
