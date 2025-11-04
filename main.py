from processing import CDirectory
from utils.path import get_cdirectory

from bitrix.crm import Bitrix24CRM
from config import config

def main():
    # source = get_cdirectory()
    # file_path = source / "test-1.xlsx"
    # cdir = CDirectory.from_xlsx_dump(file_path=file_path)
    # print(cdir.data.head())

    crm = Bitrix24CRM(webhook=config.BITRIX_WEBHOOK)
    contacts = crm.contacts()
    print(contacts.list())

if __name__ == "__main__":
    main()