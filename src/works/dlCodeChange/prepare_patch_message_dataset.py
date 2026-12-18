import sys
sys.path.append('.')
from src.works.dlCodeChange.data.dao.commit_files_dao import commitFilesDao, extract_modified_patches
from src.tools.commt_patch import CommitPatchParser
from src.util.data_file_rw import DataFileWriter
import pandas as pd

if __name__ == '__main__' :     
    # name_list = ['models', 'model', 'train', 'training', 'optimizer', 'attention', 'transformer', 'evaluator',
    #             'inference', 'datasets', 'evaluate' ]
    name_list = ['models']
    doc_list = extract_modified_patches(name_list)

    cursor = commitFilesDao.get_all()
    results = []    
    for doc in doc_list :         
        patch = doc['patch'] if doc.get('patch') != None else ""
        results.append({
            '_id' : doc['_id'],
            'patch' : patch,            
            'commit_message' : doc['commit_message']
        })

    DataFileWriter.to_json(f'E:/study_dl_app_code_change/data/changed_lines.json', results, str)
