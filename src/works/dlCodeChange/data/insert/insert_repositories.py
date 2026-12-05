import sys
sys.path.append('.')
from src.works.dlCodeChange.data.db_collection import col_repositories
from src.util.data_file_rw import DataFileReader
from pathlib import Path
import asyncio

async def proc(path : Path) : 
    dataset = await DataFileReader.async_from_json(path)         

    return [dataset]

async def main() : 
    dataset_path = Path('E:/study_dl_app_code_change/data/raw/REPOSITORIES')
    works = [ proc(path)  for path in dataset_path.glob('**/*.json')]
    futures = await asyncio.gather(*works) 
    results = []
    for future in futures : 
        results.extend( future )

    try : 
        col_repositories.insert_many(results, ordered = False)
    except Exception as e: 
        print(e)

if __name__ == '__main__' : 
    asyncio.run(main())   
    