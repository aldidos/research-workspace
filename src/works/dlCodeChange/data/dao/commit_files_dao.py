import sys
sys.path.append('.')
from src.database.agg_stages import project, match, lookup, unwind
from src.works.dlCodeChange.data.db_collection import col_commit_files
import pandas as pd
from src.util.data_file_rw import DataFileWriter
import re

class CommitFilesDao : 

    def get_all(self) : 
        return col_commit_files.find()

    def get_py_source_change_counts(self) : 
        stages = [
            {
                '$group' : {
                '_id' : '$filename',
                'count' : {
                    '$count' : {}
                }
            }},
            {
                '$sort' : {
                    'count' : '-1'
                }
            }
        ]
        return col_commit_files.aggregate(stages)

    def get_modified_patches(self, filename, status, changes) : 
        stage = [
            match({
                'filename' : filename, 
                'files.status' : status,
                'files.changes' : {'$lte' : changes} ####
            }), 
            lookup('commit_data', 'url', 'url', 'commit'), 
            unwind('$commit'), 
            project({
                '_id' : 1, 
                'url' : 1, 
                'filename' : 1, 
                'patch' : '$files.patch',
                'changes' : '$files.changes',
                'commit_message' : '$commit.commit.message'
            })
        ]
        return col_commit_files.aggregate(stage)

commitFilesDao = CommitFilesDao()

def extract_modified_patches(names) : 
    status = 'modified'
    changes = 30

    results = []

    for name in names : 
        filename = f'{name}.py'
        patches = commitFilesDao.get_modified_patches(filename, status, changes)
        results.extend(patches)
    
    return results       

if __name__ == '__main__' : 
    extract_modified_patches()  
    