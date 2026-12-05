import pandas as pd

def func(x) : 
    return {'page' : 1, 'per_page' : 100}    

if __name__ == '__main__' : 
    file_path = 'E:/study_dl_app_code_change/data/exp_repos_commits_endpoints.csv'
    df = pd.read_csv(file_path)
    df['params'] = df.apply(func, axis = 1)
    df.to_json('E:/study_dl_app_code_change/data/exp_repos_commits_endpoints.json', orient='records')
