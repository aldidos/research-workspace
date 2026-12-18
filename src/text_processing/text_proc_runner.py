import sys
sys.path.append('.')
from src.text_processing.text_proc_factory import TextProcFactory
from src.text_processing.text_processor import TextProcessor
from src.util.data_file_rw import DataFileReader, DataFileWriter
from src.text_processing.word_processing import WordProcessing
from pathlib import Path

def main() : 
    input_dir = f'E:/study_dl_app_code_change/data/text_analysis' ####
    output_dir = f'E:/study_dl_app_code_change/data/text_analysis/result' ####   
    stop_words = [] #### 
    k = 500 ####    
    text_field = 'message' ####
    delimiter = '.'
    type = 'default'
    text_proc : TextProcessor = TextProcFactory.create_text_procesor(type, stop_word_list = stop_words, delimiter = delimiter)    

    for file in Path(input_dir).iterdir() : 
        if file.is_file() : 
            corpus = DataFileReader.from_json( file ) 
            text_set = [ [d[text_field]] for d in corpus if d[text_field] is not None ]        

            word_lists = text_proc.run_processing(text_set)

            result_preproced = WordProcessing.join_words(word_lists)
            word_counts = WordProcessing.compute_words_count(word_lists)
            top_k_words = word_counts[0:k]

            file_name = file.name.split('.')[0]    
            DataFileWriter.to_json(f'{output_dir}/{file_name}_{text_field}_preproced.json', result_preproced)
            DataFileWriter.to_json(f'{output_dir}/{file_name}_{text_field}_word_counts.json', word_counts)
            DataFileWriter.to_json(f'{output_dir}/{file_name}_{text_field}_top_k_words.json', top_k_words)

if __name__ == '__main__' : 
    main()