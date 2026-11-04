import sys
sys.path.append('.')
from src.works.subagent.data.dao.subagent_dataset_dao import subagentDatasetDao
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv
import os
load_dotenv()

if __name__ == '__main__' : 
    df = pd.DataFrame(subagentDatasetDao.get_exp_repo_dataset())    
    work_base_dir = os.getenv('SUBAGENT_WORK_BASE_DIR')

    contributors_desc = df['contributors'].describe()
    stargazers_desc = df['stargazers'].describe()

    size_x = 16
    size_y = 10
    
    plt.figure(figsize = (size_x, size_y)) 
    plt.xlabel('#. Contributors', fontsize = 20)
    plt.xticks(fontsize = 18)
    sns.boxplot(df, x = 'contributors' )
    plt.savefig(f'{work_base_dir}/data/analysis/dataset_stat/dist-contributor.png')

    plt.figure(figsize = (size_x, size_y))
    plt.xlabel('#. Popularity', fontsize = 20)
    plt.xticks(fontsize = 18)
    sns.boxplot(df, x = 'stargazers' )
    plt.savefig(f'{work_base_dir}/data/analysis/dataset_stat/dist-popularity.png')

    main_language_counts = df['mainLanguage'].value_counts()
    lang_idx = main_language_counts.sort_values(ascending = False).index
    main_language_desc = main_language_counts.describe()    

    plt.figure(figsize = (size_x, size_y))
    sns.countplot(df, x = 'mainLanguage', order = lang_idx)
    plt.xlabel('Language', fontsize = 20)
    plt.ylabel('#. Frequency', fontsize = 20)
    plt.xticks(rotation=45, ha='right',  fontsize = 18)
    plt.yticks(fontsize = 18)
    plt.tight_layout()
    plt.savefig(f'{work_base_dir}/data/analysis/dataset_stat/main_language_counts.png')

    contributors_desc.to_csv(f'{work_base_dir}/data/analysis/dataset_stat/contributors_desc.csv')
    stargazers_desc.to_csv(f'{work_base_dir}/data/analysis/dataset_stat/stargazers_desc.csv')
    main_language_counts.to_csv(f'{work_base_dir}/data/analysis/dataset_stat/main_language_counts.csv')

    