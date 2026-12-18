import sys
sys.path.append('.')
from src.database.agg_stages import project, match, lookup
from src.works.dlCodeChange.data.db_collection import col_commits
import pandas as pd

class CommitsDao :

    def get_commit_messages(self, repo_id) : 
        stages = [
            match({'repo_id' : repo_id}),
            project({ '_id' : 0, 'url' : 1, 'message' : '$commit.message' })
        ]

        return col_commits.aggregate(stages)

    def get_download_urls(self, stages) : 
        return col_commits.aggregate(stages)    

commitDao = CommitsDao()

def extract_download_urls() : 
    keywords = ['model','train','context','differential','parameter','device','gradient','optimizer','inference',
                'validation','layer','graph','forward','cache','drawbacks','weights','backward','attribute','pipeline',
                'backend','label','argument','tensor','attention','features','environment','deepspeed','param','metric',
                'transform','gradients','kernel','weight','matrix','evaluation','sample','generator','embedding',
                'normalization','datasets','tensorflow','annotation','epoch'
                ]
    stages = [
        match({
            '$or' : [{ 'commit.message': { '$regex' : keyword } } for keyword in keywords ]        
            }),
        lookup('commit_data', 'url', 'url', 'commit'),
        match({
            'commit' : {'$size' : 0}
        }),
        project({ 
            '_id' : 0, 
            'download_url' : '$url', 
            'repo_id' : 1, 
            'id' : '$sha' 
        })
    ]
    
    urls = commitDao.get_download_urls(stages) 
    df = pd.DataFrame(urls)
    file_name = 'download_urls_commits.json'
    df.to_json(f'E:/study_dl_app_code_change/data/{file_name}', orient='records')

if __name__ == '__main__' : 
    extract_download_urls()