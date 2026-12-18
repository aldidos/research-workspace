import sys
sys.path.append('.')
from src.works.dlCodeChange.data.db_collection import col_commit_data
from src.util.data_file_rw import DataFileReader
from pathlib import Path
import asyncio

async def proc(path : Path, sem: asyncio.Semaphore) : 
    repo_id = int(path.parts[-2]) 
    async with sem :     
        dataset = await DataFileReader.async_from_json(path) 
        print(repo_id)

        url = dataset['url']
        urls = url.split('/')
        repo_fullname = f'{urls[4]}/{urls[5]}' ####
        dataset['repo_id'] = repo_id
        dataset['repo_fullname'] = repo_fullname

        return [dataset]

async def main() : 
    sem = asyncio.Semaphore(128)  
    dataset_path = Path('E:/study_dl_app_code_change/data/raw/COMMITS')
    workds = [ proc(path, sem)  for path in dataset_path.glob('**/*.json')]
    futures = await asyncio.gather(*workds) 
    results = []
    for future in futures : 
        results.extend( future )

    try : 
        col_commit_data.insert_many(results, ordered = False)
    except Exception as e: 
        print(e)

if __name__ == '__main__' : 
    asyncio.run(main())   
    