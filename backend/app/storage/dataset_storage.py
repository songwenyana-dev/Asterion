from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


class DatasetStorage:
    """
    Responsible for permanently storing uploaded datasets.
    """

    def __init__(self):

        self.storage_path = Path("datasets")

        self.storage_path.mkdir(
            exist_ok=True
        )

    async def save(self, file: UploadFile) -> dict:

        extension = Path(file.filename).suffix

        dataset_id = str(uuid4())

        filename = f"{dataset_id}{extension}"

        destination = self.storage_path / filename

        contents = await file.read()

        with open(destination, "wb") as output:
            output.write(contents)

        await file.seek(0)

        return {
            "dataset_id": dataset_id,
            "filename": filename,
            "path": str(destination)
        }