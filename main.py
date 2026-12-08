#!/usr/bin/env python3
"""
Exact 0/1 Knapsack - Packed DP (Python big integers as bitsets).
~15ms on practice test.
"""

import os
import sys
from bisect import bisect_right
from itertools import compress
from math import gcd


def _ones(B, F):
    x = 1
    k = 1
    while k * 2 <= F:
        x |= x << (k * B)
        k *= 2
    if k < F:
        x |= x << ((F - k) * B)
    return x


def cap_dp(ws, vs, W, UB, vmax):
    F = W + 1
    B = max(UB.bit_length() + 1, (UB + vmax).bit_length())
    ONES = _ones(B, F)
    H = ONES << (B - 1)
    sh = B - 1
    dp = 0
    for w, v in zip(ws, vs):
        s = (dp + v * ONES) >> (w * B)
        d = (dp | H) - s
        g = d & H
        dp = s + (d & (g - (g >> sh)))
    return dp & ((1 << B) - 1)


def comp_dp(ws, vs, D, INF, vmax):
    F = D + 1
    B = (INF + vmax).bit_length() + 1
    ONES = _ones(B, F)
    H = ONES << (B - 1)
    sh = B - 1
    half = 1 << sh
    dp = INF * (ONES >> B)
    for w, v in zip(ws, vs):
        d = dp + (half - v) * ONES - (dp >> (w * B))
        g = d & H
        dp -= d & (g - (g >> sh))
    return dp & ((1 << B) - 1)


def val_dp(ws, vs, W, V):
    INF = W + 1
    F = V + 1
    B = (INF + max(ws)).bit_length() + 1
    ONES = _ones(B, F)
    H = ONES << (B - 1)
    sh = B - 1
    half = 1 << sh
    dp = INF * (ONES >> B)
    for w, v in zip(ws, vs):
        d = dp + (half - w) * ONES - (dp >> (v * B))
        g = d & H
        dp -= d & (g - (g >> sh))
    e = ((W * ONES + H) - dp) & H
    p = (e & -e).bit_length() - 1
    return V - p // B


def mitm(ws, vs, W):
    n = len(ws)
    order = sorted(range(n), key=ws.__getitem__, reverse=True)
    K = sum(vs).bit_length() + 1
    MASK = (1 << K) - 1
    LIM = (W << K) | MASK

    def gen(idxs):
        L = [MASK]
        for i in idxs:
            c = (ws[i] << K) - vs[i]
            cut = bisect_right(L, LIM - c)
            if cut == len(L):
                M = L + [x + c for x in L]
            else:
                M = L + [x + c for x in L[:cut]]
            M.sort()
            cur = MASK + 1
            out = []
            ap = out.append
            for x in M:
                lo = x & MASK
                if lo < cur:
                    cur = lo
                    ap(x)
            L = out
        return L

    A = gen(order[0::2])
    Bl = gen(order[1::2])
    if len(A) < len(Bl):
        A, Bl = Bl, A
    Av = [MASK - (x & MASK) for x in A]
    j = len(A) - 1
    best = 0
    for x in Bl:
        lo = x & MASK
        rk = LIM + lo - x
        while A[j] > rk:
            j -= 1
        t = Av[j] + MASK - lo
        if t > best:
            best = t
    return best


def lag_ub(ws, vs, W):
    n = len(ws)
    ratios = [v / w for v, w in zip(vs, ws)]
    order = sorted(range(n), key=ratios.__getitem__, reverse=True)
    cum = 0
    p = q = 0
    for i in order:
        cum += ws[i]
        if cum > W:
            p = vs[i]
            q = ws[i]
            break
    else:
        return sum(vs)
    tot = p * W
    for v, w in zip(vs, ws):
        t = v * q - p * w
        if t > 0:
            tot += t
    return tot // q


C0 = 0.07
C1 = 0.0009


def est_dp(nI, F, B, ops):
    return nI * (ops * (C0 + C1 * (F * B / 30.0)) + 0.4)


def solve(W, ws, vs):
    n = len(ws)
    if n == 0 or W == 0:
        return 0
    sw = sum(ws)
    if sw <= W:
        return sum(vs)
    if max(ws) > W or min(vs) == 0:
        keep = [w <= W and v > 0 for w, v in zip(ws, vs)]
        ws = list(compress(ws, keep))
        vs = list(compress(vs, keep))
        n = len(ws)
        if n == 0:
            return 0
        sw = sum(ws)
        if sw <= W:
            return sum(vs)
    if n > 30:
        cnt = {}
        for w in ws:
            cnt[w] = cnt.get(w, 0) + 1
        over = {w for w, c in cnt.items() if c > W // w}
        if over:
            nw = []
            nv = []
            groups = {}
            for w, v in zip(ws, vs):
                if w in over:
                    if w in groups:
                        groups[w].append(v)
                    else:
                        groups[w] = [v]
                else:
                    nw.append(w)
                    nv.append(v)
            for w, g in groups.items():
                k = W // w
                g.sort(reverse=True)
                del g[k:]
                nw.extend([w] * len(g))
                nv.extend(g)
            ws = nw
            vs = nv
            n = len(ws)
            sw = sum(ws)
            if sw <= W:
                return sum(vs)
    if n <= 10:
        return mitm(ws, vs, W)
    mult = 1
    gw = gcd(*ws)
    if gw > 1:
        ws = [w // gw for w in ws]
        W //= gw
        sw //= gw
    gv = gcd(*vs)
    if gv > 1:
        vs = [v // gv for v in vs]
        mult = gv
    sv = sum(vs)
    vmax = max(vs)
    wmax = max(ws)
    UB = lag_ub(ws, vs, W)
    if UB > sv:
        UB = sv
    F1 = W + 1
    B1 = max(UB.bit_length() + 1, (UB + vmax).bit_length())
    best_cost = est_dp(n, F1, B1, 10)
    best_kind = 1
    D = sw - W
    B2 = (sv + 1 + vmax).bit_length() + 1
    c2 = est_dp(n, D + 1, B2, 9)
    if c2 < best_cost:
        best_cost, best_kind = c2, 2
    B3 = (W + 1 + wmax).bit_length() + 1
    c3 = est_dp(n, UB + 1, B3, 9)
    if c3 < best_cost:
        best_cost, best_kind = c3, 3
    if n <= 30:
        c4 = (1 << (n // 2)) * 0.5
        if c4 < best_cost:
            best_cost, best_kind = c4, 4
    if best_kind == 1:
        return cap_dp(ws, vs, W, UB, vmax) * mult
    if best_kind == 2:
        return (sv - comp_dp(ws, vs, D, sv + 1, vmax)) * mult
    if best_kind == 3:
        return val_dp(ws, vs, W, UB) * mult
    return mitm(ws, vs, W) * mult


def run(data):
    t = data.split()
    T = int(t[0])
    pos = 1
    out = []
    for _ in range(T):
        n = int(t[pos])
        W = int(t[pos + 1])
        pos += 2
        e = pos + 2 * n
        ws = list(map(int, t[pos:e:2]))
        vs = list(map(int, t[pos + 1:e:2]))
        pos = e
        out.append(solve(W, ws, vs))
    return "\n".join(map(str, out)) + "\n"


def process_file(in_path, out_path):
    with open(in_path, 'rb') as f:
        data = f.read()
    res = run(data)
    with open(out_path, 'w') as f:
        f.write(res)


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