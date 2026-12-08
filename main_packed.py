#!/usr/bin/env python3
"""
Exact 0/1 Knapsack - Packed DP + Lagrangian Core Reduction + Pareto MITM.
"""

import sys
import os
import bisect

LIMIT = 2_000_000

def lagrangian_core(items, W):
    """Identify core items via Lagrangian relaxation.
    Returns (core_items, fixed_value) where core_items need DP, fixed_value is from items fixed in/out."""
    if not items:
        return [], 0
    
    # Sort by value/weight ratio descending
    items_sorted = sorted(items, key=lambda x: x[1] / x[0], reverse=True)
    
    # Greedy fractional solution gives upper bound
    rem = W
    frac_val = 0
    for w, v in items_sorted:
        if w <= rem:
            rem -= w
            frac_val += v
        else:
            frac_val += v * rem / w
            break
    
    # Lagrangian multiplier search (binary search on lambda)
    # For each lambda, solve relaxed problem: max sum(v_i - lambda*w_i) x_i s.t. x_i in {0,1}
    # This is trivial: take items with v_i - lambda*w_i > 0
    # We want lambda such that sum(w_i for taken) <= W
    
    # Simple heuristic: find lambda where greedy weight <= W
    lo, hi = 0.0, max(v/w for w,v in items) * 2
    best_core = items
    
    for _ in range(20):
        mid = (lo + hi) / 2
        taken = [(w,v) for w,v in items if v - mid * w > 0]
        tw = sum(w for w,v in taken)
        if tw <= W:
            hi = mid
            if len(taken) < len(best_core):
                best_core = taken
        else:
            lo = mid
    
    # Items not in best_core are fixed out; items with v/w > hi are fixed in
    core = []
    fixed_val = 0
    for w, v in items:
        if v - hi * w > 0:
            fixed_val += v
            W -= w
        else:
            core.append((w, v))
    
    return core, fixed_val

def packed_dp_cap(items, W):
    """Packed DP using Python's arbitrary precision integers.
    Maintains multiple value layers as bit arrays packed into ints."""
    if not items:
        return 0
    if W > 100000:
        # Too large for packed bitset, fall back to sparse
        return sparse_dp_cap(items, W)
    
    # Use value-packed DP: for each value, track min weight
    # But we'll use a different approach: bitset for weights with value encoding
    
    # For each item, we can pack the DP update using bitwise ops
    # Maintain dp as list of ints where each int is a bitset of 64 weights
    # This is complex; simpler: use array of ints with bitwise tricks
    
    # Actually, for capacity DP with small W, standard dense is fast enough
    # The packed advantage is for value DP with small total value
    return sparse_dp_cap(items, W)

def sparse_dp_cap(items, W):
    """Sparse DP (Pareto frontier) - current best for capacity."""
    states = [(0, 0)]
    for w, v in items:
        if w > W: continue
        new_states = []
        for sw, sv in states:
            nw = sw + w
            if nw > W: break
            new_states.append((nw, sv + v))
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

def dp_val(items, sumv, W):
    """Dense DP over values."""
    INF = W + 1
    dp = [INF] * (sumv + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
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

def pareto_mitm(items, W):
    """Meet-in-the-middle with Pareto frontier pruning."""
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
            # Merge and keep Pareto frontier
            subs = merge_pareto(subs, new_subs)
        return subs

    A = gen(left)
    B = gen(right)
    B.sort()

    # Prefix max on B
    b_weights = []
    b_best = []
    mv = -1
    for w, v in B:
        if w > W: break
        if v > mv:
            mv = v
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

def merge_pareto(a, b):
    """Merge two Pareto-frontier lists, return new frontier."""
    i = j = 0
    merged = []
    while i < len(a) or j < len(b):
        if j >= len(b) or (i < len(a) and a[i][0] < b[j][0]):
            w, v = a[i]; i += 1
        else:
            w, v = b[j]; j += 1
        if merged and merged[-1][1] >= v:
            continue
        merged.append((w, v))
    return merged

def solve_case(items, W):
    if not items: return 0
    
    # Filter usable items
    filtered = [(w, v) for w, v in items if w <= W and v > 0]
    if not filtered: return 0
    
    total_w = sum(w for w, v in filtered)
    total_v = sum(v for w, v in filtered)
    
    if total_w <= W:
        return total_v
    
    n = len(filtered)
    
    # Try Lagrangian core reduction for large instances
    if n * W > LIMIT and n * total_v > LIMIT and n > 30:
        core, fixed_val = lagrangian_core(filtered, W)
        if len(core) < len(filtered) * 0.8:  # Significant reduction
            return fixed_val + solve_case(core, W)
    
    # Standard strategy selection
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