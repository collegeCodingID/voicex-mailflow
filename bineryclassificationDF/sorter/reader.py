import csv

def read_csv(FilePath=None):
    if FilePath is None:
        raise ValueError("FilePath cannot be None")
    with open(FilePath, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)
