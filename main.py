from tqdm import tqdm

from processing import SuppliesDirectory

from bitrix.models import DealModel
from bitrix.deals import Deals
from bitrix.crm import Bitrix24CRM

from reports.default import DefaultReport
from utils.path import get_cdirectory
from config import config


def generate_report():
    crm = Bitrix24CRM(webhook=config.BITRIX_WEBHOOK)
    deals_api = crm.deals()

    deals_dicts = []
    deals_ids = [item['ID'] for item in deals_api.list(select=['ID'])]

    print("Retriving deals data...")
    for deal_id in tqdm(deals_ids):
        deals_dicts.append(deals_api.get(deal_id=deal_id)) 
    
    deals = Deals.from_bitrix(deals_list=[DealModel.model_validate(deal_dict) for deal_dict in deals_dicts])
    
    source_directory = get_cdirectory()
    file_path = source_directory / "car_supplies.xlsx"
    supplies_dir = SuppliesDirectory.from_xlsx_dump(file_path=file_path)
    
    report = DefaultReport(deals=deals, supplies=supplies_dir)
    print(report.data)

def main():
    generate_report()

if __name__ == "__main__":
    main()