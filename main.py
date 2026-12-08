#!/usr/bin/env python3
"""
Exact 0/1 Knapsack Solver for make.fun Knapsack Blitz.

Strategies (picked per case based on bounds):
1. DP over capacities: n * W <= 2_000_000
2. DP over values: n * sum(values) <= 2_000_000
3. Meet-in-the-middle: n <= 30
4. All items fit: sum(weights) <= W
"""

import sys
import os

def solve_knapsack_dp_capacity(items, W):
    """DP over capacities: O(n * W) time, O(W) space."""
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        for cap in range(W, w - 1, -1):
            val = dp[cap - w] + v
            if val > dp[cap]:
                dp[cap] = val
    return dp[W]

def solve_knapsack_dp_value(items, max_val, W):
    """DP over values: O(n * max_val) time, O(max_val) space."""
    INF = 10**19
    dp = [INF] * (max_val + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(max_val, v - 1, -1):
            wt = dp[val - v] + w
            if wt < dp[val]:
                dp[val] = wt
    for val in range(max_val, -1, -1):
        if dp[val] <= W:
            return val
    return 0

def solve_knapsack_mitm(items, W):
    """Meet-in-the-middle: O(n * 2^(n/2)) time."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def gen_subsets(arr):
        res = [(0, 0)]
        for w, v in arr:
            res += [(w + sw, v + sv) for sw, sv in res]
        return res

    left_subs = gen_subsets(left)
    right_subs = gen_subsets(right)

    right_subs.sort(key=lambda x: x[0])
    max_v_at_weight = []
    max_v = -1
    for w, v in right_subs:
        if v > max_v:
            max_v = v
        max_v_at_weight.append(max_v)

    best = 0
    for lw, lv in left_subs:
        if lw > W:
            continue
        # Binary search on right_subs for max v with w <= W - lw
        lo, hi = 0, len(right_subs) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if right_subs[mid][0] <= W - lw:
                lo = mid + 1
            else:
                hi = mid - 1
        if hi >= 0:
            rv = max_v_at_weight[hi]
            if lv + rv > best:
                best = lv + rv
    return best

def solve_case(items, W):
    """Pick best strategy for this case."""
    if not items:
        return 0

    # Filter usable items (weight <= W)
    usable = [(w, v) for w, v in items if w <= W]
    n = len(usable)

    if n == 0:
        return 0

    total_weight = sum(w for w, _ in usable)
    if total_weight <= W:
        return sum(v for _, v in usable)

    total_value = sum(v for _, v in usable)

    # Bound checks
    if n * W <= 2_000_000:
        return solve_knapsack_dp_capacity(usable, W)
    if n * total_value <= 2_000_000:
        return solve_knapsack_dp_value(usable, total_value, W)
    if n <= 30:
        return solve_knapsack_mitm(usable, W)

    # Fallback: should not happen per problem constraints
    # But if it does, use value DP if values are small enough
    if total_value <= 2_000_000:
        return solve_knapsack_dp_value(usable, total_value, W)
    return solve_knapsack_mitm(usable, W)

def process_file(in_path, out_path):
    with open(in_path, 'r') as f:
        data = f.read().strip().split()
    if not data:
        return
    it = iter(data)
    T = int(next(it))
    results = []
    for _ in range(T):
        N = int(next(it))
        W = int(next(it))
        items = []
        for _ in range(N):
            w = int(next(it))
            v = int(next(it))
            items.append((w, v))
        results.append(str(solve_case(items, W)))
    with open(out_path, 'w') as f:
        f.write('\n'.join(results))
        if results:
            f.write('\n')

def main():
    input_dir = '/input'
    output_dir = '/output'
    os.makedirs(output_dir, exist_ok=True)

    for fname in os.listdir(input_dir):
        if fname.endswith('.in'):
            in_path = os.path.join(input_dir, fname)
            out_path = os.path.join(output_dir, fname[:-3] + '.out')
            process_file(in_path, out_path)

if __name__ == '__main__':
    main()