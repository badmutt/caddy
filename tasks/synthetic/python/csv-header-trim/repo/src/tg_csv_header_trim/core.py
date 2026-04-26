import csv
from io import StringIO
def read_records(text):
    return list(csv.DictReader(StringIO(text)))
