#!/usr/bin/env python3
"""
Exact 0/1 Knapsack Solver - External AI version 2.
"""

import sys
import os

LIMIT = 2_000_000


def dp_cap(items, W):
    items.sort()
    dp = [0] * (W + 1)
    S = 0
    d = dp
    Wloc = W

    for w, v in items:
        upper = S + w
        if upper > Wloc:
            upper = Wloc

        wi = w
        vi = v
        for c in range(upper, wi - 1, -1):
            nv = d[c - wi] + vi
            if nv > d[c]:
                d[c] = nv

        S = upper

    return d[Wloc]


def dp_val(items, sumv, W):
    items.sort(key=lambda x: x[1])

    INF = W + 1
    d = [INF] * (sumv + 1)
    d[0] = 0
    cur = 0

    for w, v in items:
        upper = cur + v
        if upper > sumv:
            upper = sumv

        wi = w
        vi = v
        for val in range(upper, vi - 1, -1):
            prev = d[val - vi] + wi
            if prev < d[val]:
                d[val] = prev

        cur += vi

    for val in range(sumv, -1, -1):
        if d[val] <= W:
            return val

    return 0


def mitm(items, W):
    n = len(items)
    mid = n // 2
    left = items[:mid]
    right = items[mid:]

    def gen(arr):
        subs = [(0, 0)]

        for w, v in arr:
            subs += [
                (sw + w, sv + v)
                for sw, sv in subs
                if sw + w <= W
            ]

        subs.sort()

        res = []
        maxv = -1
        lastw = -1

        for w, v in subs:
            if v > maxv:
                if w == lastw:
                    res[-1] = (w, v)
                else:
                    res.append((w, v))
                    lastw = w
                maxv = v

        return res

    A = gen(left)
    B = gen(right)

    j = len(B) - 1
    best = 0

    for w1, v1 in A:
        while j >= 0 and w1 + B[j][0] > W:
            j -= 1

        if j < 0:
            break

        val = v1 + B[j][1]
        if val > best:
            best = val

    return best


def solve_case(items, W, sumw, sumv):
    n = len(items)

    if n == 0:
        return 0

    if sumw <= W:
        return sumv

    best_method = None
    best_est = None

    cap_ops = n * W
    if cap_ops <= LIMIT:
        best_method = "cap"
        best_est = cap_ops

    val_ops = n * sumv
    if val_ops <= LIMIT:
        if best_est is None or val_ops < best_est:
            best_method = "val"
            best_est = val_ops

    if n <= 30:
        h = n // 2
        mitm_est = ((1 << h) + (1 << (n - h))) * 4
        if best_est is None or mitm_est < best_est:
            best_method = "mitm"
            best_est = mitm_est

    if best_method is None:
        if n <= 30:
            best_method = "mitm"
        elif cap_ops <= val_ops:
            best_method = "cap"
        else:
            best_method = "val"

    if best_method == "cap":
        return dp_cap(items, W)
    elif best_method == "val":
        return dp_val(items, sumv, W)
    else:
        return mitm(items, W)


def process_text(data):
    it = iter(map(int, data.split()))

    try:
        T = next(it)
    except StopIteration:
        return ""

    out = []

    for _ in range(T):
        N = next(it)
        W = next(it)

        items = []
        sumw = 0
        sumv = 0

        for _ in range(N):
            w = next(it)
            v = next(it)

            if w <= W and v > 0:
                items.append((w, v))
                sumw += w
                sumv += v

        if not items:
            out.append("0")
        else:
            out.append(str(solve_case(items, W, sumw, sumv)))

    return "\n".join(out)


def process_file(in_path, out_path):
    with open(in_path, 'rb') as f:
        data = f.read()
    res = process_text(data)
    with open(out_path, 'w') as f:
        f.write(res)
        if res and not res.endswith('\n'):
            f.write('\n')


def main():
    input_dir = '/input'
    output_dir = '/output'
    os.makedirs(output_dir, exist_ok=True)
    for fname in os.listdir(input_dir):
        if fname.endswith('.in'):
            process_file(os.path.join(input_dir, fname),
                         os.path.join(output_dir, fname[:-3] + '.out'))


if __name__ == '__main__':
    main()