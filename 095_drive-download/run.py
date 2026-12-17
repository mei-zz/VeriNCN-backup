import argparse
import common as c

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('prepare','prepare_test','train','test','timing','lp_prepare','lp_train','lp_test','lp_timing'))
    p.add_argument('--dataset',required=True,choices=c.DS);p.add_argument('--seed',type=int,default=0)
    p.add_argument('--arm',default='B0');p.add_argument('--host',default='NCNC',choices=('NCNC','NCN'))
    args=p.parse_args()
    if args.command=='prepare':c.verify_lock();c.prepare_context(args.dataset)
    elif args.command=='prepare_test':c.verify_lock();c.prepare_context(args.dataset,True)
    elif args.command=='train':c.train(args.dataset,args.seed,args.arm,args.host)
    elif args.command=='test':c.test_score(args.dataset,args.seed,args.arm)
    elif args.command=='timing':c.timing(args.dataset,args.arm)
    else:
        import lpformer as lp
        if args.command=='lp_prepare':lp.prepare(args.dataset)
        elif args.command=='lp_train':lp.train(args.dataset,args.seed)
        elif args.command=='lp_test':lp.test_score(args.dataset,args.seed)
        else:lp.timing(args.dataset)
