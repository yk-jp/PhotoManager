import unittest
import datetime
from utils import parse_date, get_file_info

class TestPhotoManager(unittest.TestCase):
    def test_parse_date_image_metadata(self):
        """Test parsing date from imageMediaMetadata."""
        file_metadata = {
            'imageMediaMetadata': {'time': '2026:03:22 14:30:45'},
            'createdTime': '2026-03-22T15:00:00.000Z'
        }
        expected = datetime.datetime(2026, 3, 22, 14, 30, 45)
        self.assertEqual(parse_date(file_metadata), expected)

    def test_parse_date_created_time(self):
        """Test parsing date from createdTime when imageMediaMetadata is missing."""
        file_metadata = {
            'createdTime': '2026-03-22T15:00:00.000Z'
        }
        expected = datetime.datetime(2026, 3, 22, 15, 0, 0)
        self.assertEqual(parse_date(file_metadata), expected)

    def test_parse_date_invalid_format(self):
        """Test behavior with invalid date format."""
        file_metadata = {
            'createdTime': 'invalid-date'
        }
        self.assertIsNone(parse_date(file_metadata))

    def test_parse_date_missing_metadata(self):
        """Test behavior with missing metadata."""
        file_metadata = {}
        self.assertIsNone(parse_date(file_metadata))

    def test_get_file_info_with_extension(self):
        """Test get_file_info with an explicit extension."""
        dt = datetime.datetime(2026, 3, 5, 12, 30, 45)
        year, month, day, new_name = get_file_info(dt, "IMG_1234.JPG", "JPG")
        self.assertEqual(year, "2026")
        self.assertEqual(month, "03")
        self.assertEqual(day, "5")
        self.assertEqual(new_name, "123045.JPG")

    def test_get_file_info_from_name(self):
        """Test get_file_info extracting extension from filename."""
        dt = datetime.datetime(2026, 12, 25, 9, 0, 0)
        year, month, day, new_name = get_file_info(dt, "my_photo.png")
        self.assertEqual(year, "2026")
        self.assertEqual(month, "12")
        self.assertEqual(day, "25")
        self.assertEqual(new_name, "090000.png")

    def test_get_file_info_unpadded_day(self):
        """Test that day is unpadded as requested (e.g., '5' not '05')."""
        dt = datetime.datetime(2026, 1, 1, 0, 0, 0)
        _, _, day, _ = get_file_info(dt, "test.jpg")
        self.assertEqual(day, "1")

if __name__ == '__main__':
    unittest.main()
