"""Fixed PubMed transfer of frozen experiment30; no formula search."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('pubmed_frozen_witness',ROOT/'L3_WITNESS_CONTRAST_20261020/runner.py');w=importlib.util.module_from_spec(spec);sys.modules[spec.name]=w;spec.loader.exec_module(w)
# Redirect only new outputs/cache in memory; old sources and data remain unchanged.
w.HERE=HERE;w.DS=['pubmed'];w.ARMS=['WITNESS','FOUR_LME']
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--arm',choices=w.ARMS,default='WITNESS');ap.add_argument('--seed',type=int,choices=range(3),default=0);args=ap.parse_args()
 if args.command=='prepare':w.prepare('pubmed')
 else:
  w.train('pubmed',args.seed,args.arm,100,resume=False,smoke=args.command=='smoke')
  if args.command=='train':
   path=HERE/'confirm/pubmed'/args.arm/('seed%d'%args.seed)/'result.json';r=json.loads(path.read_text());r.update(protocol_role='FIXED_PUBMED_VALIDATION_TRANSFER',training_from_initialization=True,dataset_selection='predeclared transfer on previously studied PubMed validation',new_formula_selected_using_pubmed_results=False,not_blind_test=True);w.write(path,r)
