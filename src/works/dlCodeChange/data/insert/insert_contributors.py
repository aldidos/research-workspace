import sys
sys.path.append('.')
from src.works.dlCodeChange.data.db_collection import col_contributors
from src.util.data_file_rw import DataFileReader
from pathlib import Path
import asyncio

async def proc(path : Path) :     
    dataset = await DataFileReader.async_from_json(path) 
    repo_id = int(path.name.split('.')[0])
    print(repo_id)

    for data in dataset : 
        data['repo_id'] = repo_id 

    return dataset

async def main() : 
    dataset_path = Path('E:/study_dl_app_code_change/data/raw/CONTRIBUTORS')
    workds = [ proc(path)  for path in dataset_path.glob('**/*.json')]
    futures = await asyncio.gather(*workds) 
    results = []
    for future in futures : 
        results.extend( future )

    try : 
        col_contributors.insert_many(results, ordered = False)
    except Exception as e: 
        print(e)

if __name__ == '__main__' : 
    asyncio.run(main())   
    