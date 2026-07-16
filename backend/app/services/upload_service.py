from pathlib import Path


class UploadService:
    """
    Handles dataset uploads for Asterion.
    """

    ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

    def validate_file(self, filename: str) -> bool:
        """
        Check whether the uploaded file has a supported extension.
        """

        extension = Path(filename).suffix.lower()

        return extension in self.ALLOWED_EXTENSIONS