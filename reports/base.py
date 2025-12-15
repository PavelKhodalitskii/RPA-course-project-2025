from abc import ABC, abstractmethod
from typing import List

from jinja2 import Environment, FileSystemLoader

from config import config


class BaseReport(ABC):
    TEMPLATE_NAME: str = ""
    
    def __init__(self, data):
        self._data = data.data

    @abstractmethod
    def generate(self):
        pass
    
    @abstractmethod
    def include(self):
        pass

    @abstractmethod
    def to_html(self):
        pass

    @property
    def data(self):
        return self._data
    
    @property
    def report_data(self):
        if not hasattr(self, "_report_data"):
            self._report_data = self.generate()
        return self._report_data
        

def generate_report(reports: List[BaseReport]) -> str:
    env = Environment(loader=FileSystemLoader(config.REPORTS_TEMPLATE_DIR))
    template = env.get_template('base_report.html')

    include = []

    for report in reports:
        include.append(report.include())
    
    html_content = template.render(
        title="Комплексный отчет",
        reports=include,
    )
    
    return html_content

