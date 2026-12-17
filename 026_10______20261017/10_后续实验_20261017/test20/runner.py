import argparse

import test20_common as b

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('prepare', 'score', 'smoke', 'summarize'))
    parser.add_argument('--dataset', choices=b.DATASETS)
    parser.add_argument('--seed', type=int, choices=b.SEEDS)
    parser.add_argument('--arm', choices=b.ARMS)
    args = parser.parse_args()
    if args.command == 'prepare':
        b.verify_sources()
        print(b.build_manifest(), flush=True)
    elif args.command == 'score':
        print(b.score(args.dataset, args.seed, args.arm), flush=True)
    elif args.command == 'smoke':
        print(b.score(args.dataset, args.seed, args.arm, smoke=True), flush=True)
    else:
        print(b.summarize(), flush=True)
