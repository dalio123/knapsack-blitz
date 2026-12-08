#!/usr/bin/env python3
"""
Exact 0/1 Knapsack - Ultra-optimized sparse DP.
"""

import sys
import os
import bisect

LIMIT = 2_000_000

def sparse_dp_cap(uw, uv, W):
    """Sparse DP - fully local variable binding."""
    states = [(0, 0)]
    for i in range(len(uw)):
        w = uw[i]
        v = uv[i]
        if w > W: continue
        nw_states = []
        for sw, sv in states:
            nw = sw + w
            if nw > W: break
            nw_states.append((nw, sv + v))
        # Merge with local bindings
        i = j = 0
        merged = []
        ma = merged.append
        len_s = len(states)
        len_n = len(nw_states)
        while i < len_s or j < len_n:
            if j >= len_n or (i < len_s and states[i][0] < nw_states[j][0]):
                w, v = states[i]; i += 1
            else:
                w, v = nw_states[j]; j += 1
            if merged and merged[-1][1] >= v:
                continue
            ma((w, v))
        states = merged
    return states[-1][1]

def dp_val(uw, uv, sumv, W):
    """Dense DP over values."""
    INF = W + 1
    dp = [INF] * (sumv + 1)
    dp[0] = 0
    cur = 0
    for i in range(len(uw)):
        w = uw[i]
        v = uv[i]
        upper = cur + v
        if upper > sumv: upper = sumv
        for val in range(upper, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
        cur += v
    for val in range(sumv, -1, -1):
        if dp[val] <= W:
            return val
    return 0

def pareto_mitm(uw, uv, W):
    """MITM with Pareto frontier."""
    items = list(zip(uw, uv))
    n = len(items)
    mid = n // 2
    left = items[:mid]
    right = items[mid:]

    def gen(arr):
        subs = [(0, 0)]
        for w, v in arr:
            new_subs = []
            for sw, sv in subs:
                nw = sw + w
                if nw <= W:
                    new_subs.append((nw, sv + v))
            i = j = 0
            merged = []
            ma = merged.append
            len_s = len(subs)
            len_n = len(new_subs)
            while i < len_s or j < len_n:
                if j >= len_n or (i < len_s and subs[i][0] < new_subs[j][0]):
                    w, v = subs[i]; i += 1
                else:
                    w, v = new_subs[j]; j += 1
                if merged and merged[-1][1] >= v:
                    continue
                ma((w, v))
            subs = merged
        return subs

    A = gen(left)
    B = gen(right)
    B.sort()

    b_weights = []
    b_best = []
    mv = -1
    for w, v in B:
        if w > W: break
        if v > mv: mv = v
        b_weights.append(w)
        b_best.append(mv)

    best = 0
    for w1, v1 in A:
        rem = W - w1
        idx = bisect.bisect_right(b_weights, rem) - 1
        if idx >= 0:
            val = v1 + b_best[idx]
            if val > best: best = val
    return best

def solve_case(items, W):
    if not items: return 0
    uw = []
    uv = []
    tw = 0
    tv = 0
    for w, v in items:
        if w <= W and v > 0:
            uw.append(w)
            uv.append(v)
            tw += w
            tv += v
    if not uw: return 0
    if tw <= W: return tv
    n = len(uw)
    cap_ops = n * W
    val_ops = n * tv
    if cap_ops <= LIMIT:
        return sparse_dp_cap(uw, uv, W)
    if val_ops <= LIMIT:
        # Sort by value for value DP
        idxs = sorted(range(n), key=lambda i: uv[i])
        suw = [uw[i] for i in idxs]
        suv = [uv[i] for i in idxs]
        return dp_val(suw, suv, tv, W)
    if n <= 30:
        return pareto_mitm(uw, uv, W)
    if tv <= LIMIT:
        idxs = sorted(range(n), key=lambda i: uv[i])
        suw = [uw[i] for i in idxs]
        suv = [uv[i] for i in idxs]
        return dp_val(suw, suv, tv, W)
    return pareto_mitm(uw, uv, W)

def process_file(in_path, out_path):
    with open(in_path, 'rb') as f:
        data = f.read().split()
    if not data: return
    T = int(data[0])
    out = []
    idx = 1
    for _ in range(T):
        N = int(data[idx]); W = int(data[idx+1]); idx += 2
        items = []
        for __ in range(N):
            w = int(data[idx]); v = int(data[idx+1]); idx += 2
            items.append((w, v))
        out.append(str(solve_case(items, W)))
    with open(out_path, 'w') as f:
        f.write('\n'.join(out))
        if out: f.write('\n')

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