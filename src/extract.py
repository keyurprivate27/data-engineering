from io import BytesIO
import pandas as pd
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
import config

credential = DefaultAzureCredential()

blob_service = BlobServiceClient(
    account_url=f"https://{config.ACCOUNT_NAME}.blob.core.windows.net",
    credential=credential
)

blob_client = blob_service.get_blob_client(
    container=config.CONTAINER,
    blob=config.BLOB_NAME
)

data = blob_client.download_blob().readall()

df = pd.read_csv(BytesIO(data))

print(df)

df.to_csv("../input/employee.csv", index=False)

