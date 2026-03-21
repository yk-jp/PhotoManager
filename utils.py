import datetime
import os

def parse_date(file_metadata):
    """Parses the capture time from Google Drive file metadata."""
    created_time_str = file_metadata.get('imageMediaMetadata', {}).get('time')
    
    if not created_time_str:
        created_time_str = file_metadata.get('createdTime')
    
    if not created_time_str:
        return None

    # Parse time: 2026:01:15 12:30:45 or 2026-01-15T12:30:45.000Z
    try:
        if 'T' in created_time_str:
            return datetime.datetime.strptime(created_time_str[:19], '%Y-%m-%dT%H:%M:%S')
        else:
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
