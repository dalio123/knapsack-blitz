#!/usr/bin/env python3
"""
Exact 0/1 Knapsack Solver - Ultra-optimized with sparse DP for capacity.
"""

import sys
import os
import bisect

def dp_cap(uw, uv, W):
    # Sparse DP: maintain list of (weight, value) pairs, non-dominated
    states = [(0, 0)]
    for w, v in zip(uw, uv):
        if w > W: continue
        new_states = []
        for sw, sv in states:
            nw = sw + w
            if nw > W: break
            new_states.append((nw, sv + v))
        # Merge states and new_states, keep non-dominated (value strictly increasing)
        i = j = 0
        merged = []
        while i < len(states) or j < len(new_states):
            if j >= len(new_states) or (i < len(states) and states[i][0] < new_states[j][0]):
                w, v = states[i]; i += 1
            else:
                w, v = new_states[j]; j += 1
            if merged and merged[-1][1] >= v:
                continue
            merged.append((w, v))
        states = merged
    return max(v for _, v in states)

def dp_val(uw, uv, max_val, W):
    INF = 10**19
    dp = [INF] * (max_val + 1)
    dp[0] = 0
    for w, v in zip(uw, uv):
        for val in range(max_val, v - 1, -1):
            nv = dp[val - v] + w
            if nv < dp[val]:
                dp[val] = nv
    for val in range(max_val, -1, -1):
        if dp[val] <= W:
            return val
    return 0

def mitm(uw, uv, W):
    items = list(zip(uw, uv))
    n = len(items)
    half = n // 2
    lw = [0]
    lv = [0]
    for w, v in items[:half]:
        sz = len(lw)
        for i in range(sz):
            lw.append(lw[i] + w)
            lv.append(lv[i] + v)

    rw = [0]
    rv = [0]
    for w, v in items[half:]:
        sz = len(rw)
        for i in range(sz):
            rw.append(rw[i] + w)
            rv.append(rv[i] + v)

    pairs = list(zip(rw, rv))
    pairs.sort()
    rw = [p[0] for p in pairs]
    rv = [p[1] for p in pairs]

    mv = -1
    for i, v in enumerate(rv):
        if v > mv: mv = v
        rv[i] = mv

    best = 0
    br = bisect.bisect_right
    for i in range(len(lw)):
        if lw[i] > W: continue
        idx = br(rw, W - lw[i]) - 1
        if idx >= 0:
            total = lv[i] + rv[idx]
            if total > best: best = total
    return best

def solve_case(items, W):
    if not items: return 0
    uw = []
    uv = []
    tw = 0
    tv = 0
    for w, v in items:
        if w <= W:
            uw.append(w)
            uv.append(v)
            tw += w
            tv += v
    n = len(uw)
    if n == 0: return 0
    if tw <= W: return tv
    if n * W <= 2_000_000:
        return dp_cap(uw, uv, W)
    if n * tv <= 2_000_000:
        return dp_val(uw, uv, tv, W)
    if n <= 30:
        return mitm(uw, uv, W)
    if tv <= 2_000_000:
        return dp_val(uw, uv, tv, W)
    return mitm(uw, uv, W)

def process_file(in_path, out_path):
    with open(in_path, 'rb') as f:
        data = f.read().split()
    if not data: return
    T = int(data[0])
    out = []
    append = out.append
    idx = 1
    for _ in range(T):
        N = int(data[idx]); W = int(data[idx+1]); idx += 2
        items = []
        for __ in range(N):
            w = int(data[idx]); v = int(data[idx+1]); idx += 2
            items.append((w, v))
        append(str(solve_case(items, W)))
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