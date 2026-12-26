import json
import os
import pkgutil

from typing import Any

# blatantly copied from the minecraft ap world because why not
def load_data_file(*args) -> list[dict[str, Any]]:
    data_directory = "data"
    fname = os.path.join(data_directory, *args)

    try:
        filedata = json.loads(pkgutil.get_data(__name__, fname).decode())
    except:
        filedata = []

    return filedata

