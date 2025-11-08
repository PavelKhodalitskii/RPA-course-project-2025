from abc import ABC, abstractmethod


class BaseReport(ABC):
    def __init__(self, data):
        self._data = data

    @abstractmethod
    def generate(self):
        pass

    @abstractmethod
    def to_html(self):
        pass

    @property
    def data(self):
        return self._data
        