import pytest

from app.services.dataset_reader import DatasetReader
from app.services.upload_service import UploadService
from app.storage.dataset_storage import DatasetStorage


def test_validate_csv_file():
    service = UploadService()

    assert service.validate_file("sales.csv") is True


def test_validate_excel_file():
    service = UploadService()

    assert service.validate_file("report.xlsx") is True


def test_reject_pdf_file():
    service = UploadService()

    assert service.validate_file("document.pdf") is False


def test_reject_image_file():
    service = UploadService()

    assert service.validate_file("photo.jpg") is False


def test_max_file_size_enforced():
    service = UploadService()

    assert service.MAX_FILE_SIZE == 100 * 1024 * 1024


def test_storage_max_file_size_enforced():
    storage = DatasetStorage()

    assert storage.MAX_FILE_SIZE == 100 * 1024 * 1024


def test_reject_path_traversal_filename():
    reader = DatasetReader()

    with pytest.raises(ValueError, match="path traversal"):
        reader.read_from_disk("../../etc/passwd")


def test_reject_absolute_path_filename():
    reader = DatasetReader()

    with pytest.raises(ValueError, match="path traversal"):
        reader.read_from_disk("/etc/passwd")


def test_reject_backslash_path_traversal():
    reader = DatasetReader()

    with pytest.raises(ValueError, match="path traversal"):
        reader.read_from_disk("..\\..\\windows\\system32\\config\\sam")