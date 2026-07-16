from pathlib import Path

from fastapi import UploadFile


class UploadService:
    """
    Handles dataset upload validation.
    """

    ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

    def validate_file(self, filename: str) -> bool:
        """
        Validate the uploaded file extension.
        """

        extension = Path(filename).suffix.lower()

        return extension in self.ALLOWED_EXTENSIONS

    async def validate_upload(self, file: UploadFile) -> bool:
        """
        Validate an uploaded FastAPI file.
        """

        return self.validate_file(file.filename)