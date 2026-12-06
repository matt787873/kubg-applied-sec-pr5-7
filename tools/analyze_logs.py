import argparse
import collections
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('path', type=Path)
parser.add_argument('--event')
parser.add_argument('--user')
parser.add_argument('--since', help='UTC timestamp, e.g. 2026-12-11T18:00:00Z')
args = parser.parse_args()
events = []
with args.path.open() as stream:
    for line in stream:
        entry = json.loads(line)
        if args.event and entry['msg'] != args.event:
            continue
        if args.user and entry.get('user') != args.user:
            continue
        if args.since and entry['ts'] < args.since:
            continue
        events.append(entry)
print('Events:', dict(collections.Counter(e['msg'] for e in events)))
