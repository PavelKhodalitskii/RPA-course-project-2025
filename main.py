from processing import CDirectory
from utils.path import get_cdirectory


def main():
    source = get_cdirectory()
    file_path = source / "test-1.xlsx"
    cdir = CDirectory.from_xlsx_dump(file_path=file_path)
    print(cdir.data.head())

if __name__ == "__main__":
    main()