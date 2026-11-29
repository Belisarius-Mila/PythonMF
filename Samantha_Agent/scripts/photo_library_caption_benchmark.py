#!/usr/bin/env python3
"""Explicit local-only load benchmark; synthetic text, no Photos or model APIs."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from app.photo_library_caption_index import ROOT,E5Encoder,CaptionIndex,encoded
from app.file_persistence import atomic_write_json


def benchmark():
    import time,statistics
    started=time.perf_counter();encoder=E5Encoder();load=time.perf_counter()-started
    root=ROOT/'benchmark-20000';index=CaptionIndex(root/'index.sqlite3',encoder)
    subjects=['Na rybníce pluje labuť se světlým peřím a dlouhým krkem.',
              'Černý kos sedí před bílou zdí domu.',
              'Žena jede na jízdním kole po cyklostezce.',
              'Dítě objímá oranžovou plyšovou lišku.',
              'Červené auto stojí u žlutého domu.',
              'Na stole je modrá váza se žlutými květinami.',
              'Lidé v zimním oblečení stojí v hlubokém sněhu.',
              'V kuchyni leží na talíři nakrájené ovoce.']
    scenes=['V pozadí je les.','Kolem jsou zelené stromy.','V dálce je malý dům.','Obloha je zatažená.',
            'Je vidět cesta.','Vlevo stojí plot.','Pozadí je rozostřené.','Slunce vytváří dlouhé stíny.']
    light=['Scéna je osvětlená denním světlem.','Scéna je zachycená za soumraku.']
    templates=[{'description':a+' '+b+' '+c,'scene':'','objects':[],'visible_text':[],'uncertainties':[]}
               for a in subjects for b in scenes for c in light]
    build_started=time.perf_counter();new_texts=0;changed=0
    for offset in range(0,20000,500):
        documents=[{'key':f'fixture-{i:05}','caption':templates[i%len(templates)],
                    'snapshot':{'asset_id':f'synthetic-{i}','fingerprint':f'{i:064x}','created_at':'2026-11-01T12:00:00Z'}} for i in range(offset,offset+500)]
        result=index.sync(documents);new_texts+=result['encoded_unique_texts'];changed+=result['changed']
    build=time.perf_counter()-build_started
    queries=['bílý pták','člověk na bicyklu','dítě s plyšovým zvířetem','zimní procházka','květiny ve váze','ovoce v kuchyni']
    measurements={}
    for mode in ['lexical','semantic','hybrid']:
        times=[];first=None
        for query in queries:
            before=time.perf_counter();result=index.search(query,limit=200,mode=mode);elapsed=time.perf_counter()-before
            times.append(elapsed)
            if first is None:first=elapsed
        measurements[mode]={'first_seconds':round(first,6),'median_seconds':round(statistics.median(times),6),
                            'max_seconds':round(max(times),6),'returned_last':len(result['candidates'])}
    result={'documents':20000,'unique_description_templates':len(templates),'synthetic_repeated_templates':True,
            'encoder_load_seconds':round(load,3),'index_sync_seconds':round(build,3),'new_texts_encoded':new_texts,'documents_changed':changed,
            'query_count_per_mode':len(queries),'candidate_limit':200,'measurements':measurements,'api_credits':0,'paid_calls':0,
            'private_images_read':0,'remote_inference':False,
            'limits':'Load test on20,000 records made from128 synthetic repeated descriptions; not relevance or build-time evidence for20,000 distinct real photographs.'}
    atomic_write_json(root/'result.json',result);return result


if __name__=='__main__':
    if '--worker' in sys.argv:print(encoded(benchmark()))
    elif '--confirmed' in sys.argv:
        import subprocess,time
        started=time.perf_counter()
        result=subprocess.run([str(ROOT/'runtime/bin/python'),str(Path(__file__).resolve()),'--worker'],capture_output=True,text=True,check=True,timeout=300)
        value=json.loads(result.stdout);value['process_total_seconds']=round(time.perf_counter()-started,3)
        atomic_write_json(ROOT/'benchmark-20000/receipt.json',value);print(encoded(value))
    else:raise SystemExit('Zátěžová zkouška vyžaduje --confirmed.')
