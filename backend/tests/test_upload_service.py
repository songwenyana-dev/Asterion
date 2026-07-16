from app.services.upload_service import UploadService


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