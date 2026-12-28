import os, sys
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    masks = list({m for m in masks if m})
    union = 0
    for m in masks: union |= m
    if union != full: return -1
    # remove dominated sets (subset of another)
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        if not any(m | k == k for k in kept):
            kept.append(m)
    masks = kept
    # element -> sets covering it; block[e] = union of sets containing e
    cover = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm; cover[b.bit_length() - 1].append(i); mm ^= b
    block = []
    for e in range(U):
        u = 0
        for i in cover[e]: u |= masks[i]
        block.append(u)
    order = sorted(range(U), key=lambda e: len(cover[e]))
    maxcov = max(m.bit_count() for m in masks)

    for c in cover:
        c.sort(key=lambda i: -masks[i].bit_count())
    def packing(unc, cap=99):
        cnt = 0; blocked = 0
        for e in order:
            bit = 1 << e
            if unc & bit and not blocked & bit:
                cnt += 1
                if cnt > cap: return cnt
                blocked |= block[e]
        return cnt

    # greedy upper bound
    unc = full; ub = 0
    while unc:
        m = max(masks, key=lambda m: (m & unc).bit_count())
        unc &= ~m; ub += 1

    failed = {}
    def dfs(unc, k):
        if not unc: return True
        if k == 0: return False
        if k == 1: return any(unc | m == m for m in masks)
        if failed.get(unc, -1) >= k: return False
        if (unc.bit_count() + maxcov - 1) // maxcov > k:
            failed[unc] = k; return False
        if packing(unc, k) > k:
            failed[unc] = k; return False
        # MRV: uncovered element with fewest covering sets
        best_e = -1; best_c = None
        u = unc
        while u:
            b = u & -u; e = b.bit_length() - 1; u ^= b
            c = cover[e]
            if best_c is None or len(c) < len(best_c):
                best_e = e; best_c = c
                if len(c) <= 1: break
        cands = sorted(best_c, key=lambda i: -(masks[i] & unc).bit_count())
        seen = []
        for i in cands:
            mi = masks[i] & unc
            if any(mi | s == s for s in seen): continue
            seen.append(mi)
            if dfs(unc & ~masks[i], k - 1): return True
        if failed.get(unc, -1) < k: failed[unc] = k
        return False

    for k in range(packing(full), ub):
        if dfs(full, k): return k
    return ub

def main():
    name = os.listdir('/input')[0]
    data = list(map(int, open('/input/' + name, 'rb').read().split()))
    out = []
    if data:
        t = data[0]; p = 1
        for _ in range(t):
            U, M = data[p], data[p + 1]; p += 2
            masks = []
            for _ in range(M):
                k = data[p]; p += 1; m = 0
                for e in data[p:p + k]: m |= 1 << e
                p += k; masks.append(m)
            out.append(str(solve_one(U, masks)))
    with open('/output/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(out) + ('\n' if out else ''))

main()
