"""Recalculate the figures in Annex 3 from anonymised simulation records."""
import csv
from decimal import Decimal as D
from pathlib import Path

EXPECTED = {
    'EG9': (1000, 732, 439, 411, '21.56', '0.37'),
    'EG11': (1228, 851, 434, 413, '9.16', '0.3094'),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def check(sample):
    with Path(__file__).with_name(sample + '.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    count, closed, wins, unknown, net, drawdown = EXPECTED[sample]
    require(len(rows) == count, sample)
    balance = peak = loss = D(0)
    for i, row in enumerate(rows, 1):
        require(int(row['id']) == i, i)
        for key in ['closed', 'known']:
            require(row[key] in ('0', '1'), key)
        calculated = D(row['gross']) - sum(D(row[k]) for k in ['venue','routing','failed'])
        require(abs(calculated - D(row['pnl'])) < D('1e-8'), i)
        balance += D(row['pnl'])
        peak = max(peak, balance)
        loss = max(loss, peak - balance)
    filled = [r for r in rows if r['closed'] == '1']
    require(len(filled) == closed, 'closed')
    require(sum(D(r['pnl']) > 0 for r in filled) == wins, 'wins')
    require(sum(r['known'] == '0' for r in filled) == unknown, 'unknown')
    require(balance.quantize(D(net)) == D(net), 'net')
    require(loss.quantize(D(drawdown)) == D(drawdown), 'drawdown')
    if sample == 'EG9':
        early = [r for r in rows if r['early_closed'] == '1']
        require(len(early) == 893 and sum(int(r['inside']) for r in early) == 459, 'early')
        known = sum(D(r['pnl']) for r in rows if r['known'] == '1')
        require(round(known, 2) == D('5.40'), 'known')
        stress = sum(D(r['plus2']) for r in rows)
        require(round(stress, 3) == D('0.441'), 'plus2')
    else:
        stress = sum(D(r['shift150']) for r in rows)
        require(round(stress, 3) == D('-1.095'), 'shift150')
    print(sample, 'PASS', count, closed, wins, unknown, 'SOL', balance, 'DD', loss, 'stress', stress)

if __name__ == '__main__':
    for name in EXPECTED:
        check(name)
