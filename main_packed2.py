#!/usr/bin/env python3
"""
Exact 0/1 Knapsack - Packed DP using Python big integers as bitsets.
"""

import sys
import os
import bisect

LIMIT = 2_000_000

def packed_dp_cap(items, W):
    """Packed DP: use Python int as bitset for achievable weights.
    For each value, maintain a bitset of weights achieving that value.
    Since values up to 10^9, we pack multiple values per int.
    """
    if not items:
        return 0
    # Use the standard sparse DP for now - packed bitset over W is only good for small W
    return sparse_dp_cap(items, W)

def sparse_dp_cap(items, W):
    """Sparse DP (Pareto frontier) - highly optimized."""
    states = [(0, 0)]
    append = states.append
    for w, v in items:
        if w > W: continue
        nw_states = []
        for sw, sv in states:
            nw = sw + w
            if nw > W: break
            nw_states.append((nw, sv + v))
        # In-place merge
        i = j = 0
        merged = []
        merged_append = merged.append
        len_states = len(states)
        len_new = len(nw_states)
        while i < len_states or j < len_new:
            if j >= len_new or (i < len_states and states[i][0] < nw_states[j][0]):
                w, v = states[i]; i += 1
            else:
                w, v = nw_states[j]; j += 1
            if merged and merged[-1][1] >= v:
                continue
            merged_append((w, v))
        states = merged
    return states[-1][1]

def dp_val(items, sumv, W):
    """Dense DP over values - optimized loop."""
    INF = W + 1
    dp = [INF] * (sumv + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        upper = cur + v
        if upper > sumv: upper = sumv
        # Unroll inner loop slightly
        for val in range(upper, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
        cur += v
    for val in range(sumv, -1, -1):
        if dp[val] <= W:
            return val
    return 0

def pareto_mitm(items, W):
    """MITM with Pareto frontier."""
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
            # Merge Pareto
            i = j = 0
            merged = []
            while i < len(subs) or j < len(new_subs):
                if j >= len(new_subs) or (i < len(subs) and subs[i][0] < new_subs[j][0]):
                    w, v = subs[i]; i += 1
                else:
                    w, v = new_subs[j]; j += 1
                if merged and merged[-1][1] >= v:
                    continue
                merged.append((w, v))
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
    
    # Filter usable items
    filtered = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= W and v > 0:
            filtered.append((w, v))
            total_w += w
            total_v += v
    
    if not filtered: return 0
    if total_w <= W: return total_v
    
    n = len(filtered)
    cap_ops = n * W
    val_ops = n * total_v
    
    if cap_ops <= LIMIT:
        return sparse_dp_cap(filtered, W)
    if val_ops <= LIMIT:
        filtered.sort(key=lambda x: x[1])
        return dp_val(filtered, total_v, W)
    if n <= 30:
        return pareto_mitm(filtered, W)
    if total_v <= LIMIT:
        filtered.sort(key=lambda x: x[1])
        return dp_val(filtered, total_v, W)
    return pareto_mitm(filtered, W)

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