import sys
sys.path.append('.')
from src.works.subagent.data.dao.subagent_file_text_dao import col_subagent_file_text
from src.tools.subagent_frontmatter_parser import SubagentFrontmatterParser
from src.util.data_file_rw import DataFileWriter

if __name__ == '__main__' : 
    subagent_docs = [doc for doc in col_subagent_file_text.find()]
    parser = SubagentFrontmatterParser()

    errors = []    
    results = []

    for s_doc in subagent_docs : 
        try : 
            res = parser.parse(s_doc['text'])
            name = res.get('name')
            desc = res.get('description')
            if not name or not desc :
                continue
            name_desc = f"{name}:{desc}"

            results.append({
                '_id' : s_doc['_id'],
                'text' : name_desc
            })

        except Exception as e :
            errors.append(s_doc['_id'])
            print(e)

    DataFileWriter.to_json('E:/research_subagent/data/subagent_descriptions.json', results, str)

    print( errors )
    print( len(errors) )