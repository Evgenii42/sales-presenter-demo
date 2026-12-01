"""Small derived UI views; copies are aliases, never counted as new model calls."""
from n8n_editorial import LAB,read,save

def main():
    for version,tuned in [('v9',False),('v11',False),('v11',True)]:
        source=LAB/f'iterations/{version}/{"tuned-google-review" if tuned else "google-review"}/summary.json'
        if not source.exists():continue
        folder=LAB/f'iterations/{version}/{"tuning-compare" if tuned else "compare"}'
        mapping={'kimi_current':'iterations/v7/validation/candidate.json'}
        if tuned:
            mapping.update(local_baseline='iterations/v11/structured/writing/baseline.json',local_author_settings='iterations/v11/author-settings/writer.json')
        else:
            if version=='v9':mapping['local_batch']='iterations/v9/development/writer.json'
            mapping.update({f'local_{arm}':f'iterations/{version}/structured/writing/{arm}.json' for arm in ['baseline','world','r1_world']})
        for mode,path in mapping.items():save(folder/f'{mode}.json',{**read(LAB/path),'alias_of':path,'new_generation':False})
        save(folder/'reviews/summary.json',{**read(source),'derived_from':str(source.relative_to(LAB)),'new_review':False})
        print('Materialized',folder.relative_to(LAB),len(mapping),'arms')

if __name__=='__main__':main()
