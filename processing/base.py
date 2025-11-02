from pathlib import Path

import pandas as pd


class CDirectory:
    @classmethod
    def from_xlsx_dump(cls, file_path):
        obj = cls()
        obj._data = pd.read_excel(file_path)
        return obj
    
    @property
    def data(self):
        return self._data