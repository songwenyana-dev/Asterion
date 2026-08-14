from pathlib import Path

from fastapi import UploadFile


class UploadService:
    """
    Handles dataset upload validation.

    Security constraints:
        - Only allows .csv and .xlsx extensions.
        - Enforces maximum file size.
        - Validates content-type where available.
    """

    ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
    MAX_FILE_SIZE = 100 * 1024 * 1024
    ALLOWED_CONTENT_TYPES = {
        ".csv": {"text/csv", "application/vnd.ms-excel", "text/plain"},
        ".xlsx": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
    }

    def validate_file(self, filename: str) -> bool:
        """
        Validate the uploaded file extension.
        """

        extension = Path(filename).suffix.lower()

        return extension in self.ALLOWED_EXTENSIONS

    def validate_size(self, file: UploadFile) -> bool:
        """
        Validate the uploaded file size.
        """

        if file.size is not None:
            return file.size <= self.MAX_FILE_SIZE

        return True

    def validate_content_type(self, file: UploadFile) -> bool:
        """
        Validate the uploaded file content type.
        """

        if not file.content_type:
            return True

        extension = Path(file.filename).suffix.lower()
        allowed = self.ALLOWED_CONTENT_TYPES.get(extension, set())

        return file.content_type in allowed or file.content_type == "application/octet-stream"

    async def validate_upload(self, file: UploadFile) -> bool:
        """
        Validate an uploaded FastAPI file.
        """

        if not self.validate_file(file.filename):
            return False

        if not self.validate_size(file):
            return False

        if not self.validate_content_type(file):
            return False

        return True