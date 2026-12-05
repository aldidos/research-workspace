import sys
sys.path.append('.')
from src.works.dlCodeChange.data.db_collection import col_repositories
from src.database.agg_stages import match, project
from src.database.exp_stat import And, toLower
import pandas as pd

class RepositoriesDao : 
    def filter_repos(self) : 
        filtering_words = ['awesome', 'curated', 'list', 'course', 'lecture', 'collection', 'paper', 'example', 'tutorial' ]

        match_filter = [ { 'description' : {'$not' : {'$regex' : f_word } }} for f_word in filtering_words ]
        match_filter.append({'language' : 'Python'})

        stages = [
            project( {'description' : toLower('$description'), 
                        'id' : 1, 
                        'full_name' : 1, 
                        'html_url' : 1, 
                        'language' : 1
                        } ), 
            match( 
                And(
                    match_filter
                )
            ) 
        ]
        return col_repositories.aggregate(stages)

repositoriesDao = RepositoriesDao()

if __name__ == '__main__' : 
    cursor = repositoriesDao.filter_repos()
    df = pd.DataFrame(cursor)

    df.to_csv(f'E:/study_dl_app_code_change/data/candidate_dl_repos_2.csv') 