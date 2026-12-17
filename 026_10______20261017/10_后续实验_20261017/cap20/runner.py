import argparse

import cap20_common as b

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('prepare', 'train', 'smoke', 'summarize'))
    parser.add_argument('--dataset', choices=b.DATASETS)
    parser.add_argument('--seed', type=int, choices=b.SEEDS)
    parser.add_argument('--arm', choices=b.ARMS)
    args = parser.parse_args()
    if args.command == 'prepare':
        print(b.prepare_all(), flush=True)
    elif args.command == 'train':
        print(b.train(args.dataset, args.seed, args.arm), flush=True)
    elif args.command == 'smoke':
        print(b.train(args.dataset, args.seed, args.arm, smoke=True), flush=True)
    else:
        print(b.summarize(), flush=True)
