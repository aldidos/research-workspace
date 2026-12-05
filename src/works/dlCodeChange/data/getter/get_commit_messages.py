import sys
sys.path.append('.')
from src.works.dlCodeChange.data.dao.commits_dao import commitDao
import pandas as pd
import json

if __name__ == '__main__' : 
    repo_id = 176982014
    commit_messages = commitDao.get_commit_messages(repo_id)   
    df = pd.DataFrame(commit_messages)

    out_file_path = 'E:/study_dl_app_code_change/data/analysis/commit_messages.json'
    records = df.to_dict(orient="records")
    with open(out_file_path, "w", encoding="utf-8", errors="replace") as f:
        json.dump(records, f, ensure_ascii=False, indent=2, default = str)