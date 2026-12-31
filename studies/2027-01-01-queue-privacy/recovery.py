"""A separate two-attempt transition with the same handler."""
import csv
import logging
import sys
from pathlib import Path
from queue import Queue
from lab import ARMS, event, handler, code


def sequence(arm):
    q = Queue(1)
    q.put_nowait(None)
    h = handler(arm,q)
    previous = logging.raiseExceptions
    try:
        logging.raiseExceptions = False
        for i in range(2):
            h.handle(event(arm,'argument','READ'))
            if not i:
                rejected = int(q.get_nowait() is None)
        return [arm, rejected, code(q.get_nowait().route), getattr(h,'drops',0)]
    finally:
        logging.raiseExceptions = previous
        h.close()


if __name__=='__main__':
    with (Path(sys.argv[1])/'recovery.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['arm','first_rejected','delivered','counted'])
        writer.writerows(map(sequence,ARMS))
