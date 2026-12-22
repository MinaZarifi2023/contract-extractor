"""Download the CUAD contracts (about 18 MB zipped) into data/."""
import io
import urllib.request
import zipfile

URL = "https://raw.githubusercontent.com/TheAtticusProject/cuad/main/data.zip"

print("Downloading CUAD ...")
with urllib.request.urlopen(URL) as response:
    archive = zipfile.ZipFile(io.BytesIO(response.read()))
archive.extract("CUADv1.json", "data")
print("Saved data/CUADv1.json")
