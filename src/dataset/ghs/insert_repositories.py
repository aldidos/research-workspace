import sys
sys.path.append('.')
from src.util.data_file_rw import  DataFileReader
from src.dataset.ghs.db_collections import col_repositories
import pandas as pd
from datetime import datetime

if __name__ == '__main__' : 
    file_path = 'E:/research_dataset/GHS dataset/repositories-2021-03-08.csv'
    dataset = DataFileReader.from_csv(file_path)    

    col_repositories.insert_many(dataset)