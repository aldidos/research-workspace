import sys
sys.path.append('.')
from src.database.agg_stages import project, match
from src.works.dlCodeChange.data.db_collection import col_commits
import pandas as pd

class CommitsDao :

    def get_commit_messages(self, repo_id) : 
        stages = [
            match({'repo_id' : repo_id}),
            project({ '_id' : 0, 'url' : 1, 'message' : '$commit.message' })
        ]

        return col_commits.aggregate(stages)

    def get_download_urls(self) : 
        stages = [
            project({ 
                '_id' : 0, 
                'download_url' : '$url', 
                'repo_id' : 1, 
                'id' : '$sha' 
                })
        ]

        return col_commits.aggregate(stages)

commitDao = CommitsDao()

if __name__ == '__main__' : 
    repo_id = 176982014
    commit_messages = commitDao.get_commit_messages(repo_id)   
    df = pd.DataFrame(commit_messages)
    print(df)

    urls = commitDao.get_download_urls()   
    df = pd.DataFrame(urls)
    file_name = 'download_urls_commits.json'
    df.to_json(f'E:/study_dl_app_code_change/data/{file_name}', orient='records')
    print(df)