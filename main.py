import os, sys, math
sys.setrecursionlimit(10000)
# Deterministic perturbation factors for the repeated rarity-greedy passes.
PERTURB_FACTORS=[math.exp(0.5*math.sin(i*12.9898)*math.cos(i*78.233)) for i in range(1024)]
def solve_instance(U, masks, seed=0):
    full0=(1<<U)-1; union=0
    for m in masks: union|=m
    if union!=full0: return -1
    uncovered=full0; forced=0
    while True:
        masks=list(set(m&uncovered for m in masks if m&uncovered))
        if not uncovered: return forced
        masks.sort(key=lambda m:-m.bit_count()); kept=[]
        for m in masks:
            for k in kept:
                if m&~k==0: break
            else: kept.append(m)
        masks=kept
        # freq / essential
        freq={}
        only={}
        for i,m in enumerate(masks):
            x=m
            while x:
                b=x&-x; e=b.bit_length()-1
                freq[e]=freq.get(e,0)+1; only[e]=i; x^=b
        essential=set(only[e] for e,c in freq.items() if c==1)
        if not essential: break
        forced+=len(essential)
        cov=0
        for i in essential: cov|=masks[i]
        uncovered&=~cov
    # compact remap remaining elements, rare first
    elems=[]
    x=uncovered
    while x:
        b=x&-x; elems.append(b.bit_length()-1); x^=b
    freq={e:0 for e in elems}
    for m in masks:
        y=m&uncovered
        while y:
            b=y&-y; freq[b.bit_length()-1]+=1; y^=b
    elems.sort(key=lambda e:freq[e])
    remap={e:i for i,e in enumerate(elems)}
    n=len(elems); full=(1<<n)-1
    ms=[]
    for m in masks:
        mm=0; y=m&uncovered
        while y:
            b=y&-y; mm|=1<<remap[b.bit_length()-1]; y^=b
        if mm: ms.append(mm)
    masks=ms
    set_elems=[]
    for m in masks:
        els=[];x=m
        while x:
            b=x&-x; els.append(b.bit_length()-1); x^=b
        set_elems.append(els)
    elem_sets=[[] for _ in range(n)]
    for i,els in enumerate(set_elems):
        for e in els: elem_sets[e].append(i)
    rarity=[1.0/len(elem_sets[e]) for e in range(n)]
    rscore=[sum(rarity[e] for e in els) for els in set_elems]
    by_elem=[]
    for e in range(n):
        lst=sorted(elem_sets[e],key=lambda i:-rscore[i])
        by_elem.append([masks[i] for i in lst])
    conflict=[0]*n
    for e in range(n):
        c=0
        for m in by_elem[e]: c|=m
        conflict[e]=c
    maxsize=max(m.bit_count() for m in masks)
    sizes=sorted((m.bit_count() for m in masks),reverse=True)
    prefix=[0]
    for s in sizes: prefix.append(prefix[-1]+s)
    def greedy(weights):
        scores=[sum(weights[e] for e in els) for els in set_elems]
        unc=full; cnt=0
        while unc:
            i=max(range(len(masks)),key=scores.__getitem__)
            m=masks[i]; cnt+=1; new=m&unc; unc&=~m
            x=new
            while x:
                b=x&-x; e=b.bit_length()-1; we=weights[e]
                for j in elem_sets[e]: scores[j]-=we
                x^=b
        return cnt
    ub=min(greedy(rarity),greedy([1.0]*n))
    for r in range(3):
        w=[rarity[e]*PERTURB_FACTORS[(e*31+r*101+seed*7)&1023] for e in range(n)]
        c=greedy(w)
        if c<ub: ub=c
    w0=[1.0/max(len(set_elems[i]) for i in elem_sets[e]) for e in range(n)]
    best_sum=sum(w0)
    for ord_e in (list(range(n)),list(range(n-1,-1,-1))):
        ww=w0[:]; slack=[1.0-sum(ww[e] for e in els) for els in set_elems]
        for e in ord_e:
            d=min(slack[i] for i in elem_sets[e])
            if d>0:
                ww[e]+=d
                for i in elem_sets[e]: slack[i]-=d
        s=sum(ww)
        if s>best_sum: best_sum=s
    u=full; pack=0
    while u:
        e=(u&-u).bit_length()-1; pack+=1; u&=~conflict[e]
    lb=max(pack,math.ceil(best_sum-1e-9),-(-n//maxsize))
    if lb>=ub: return forced+ub
    memo={}
    by=by_elem; conf=conflict; pref=prefix
    def dfs(unc,budget):
        if not unc: return True
        if budget<=0: return False
        bits=unc.bit_count()
        if pref[budget]<bits: return False
        u=unc; cnt=0
        while u:
            cnt+=1
            if cnt>budget: return False
            u&=~conf[(u&-u).bit_length()-1]
        prev=memo.get(unc,-1)
        if prev>=budget: return False
        e=(unc&-unc).bit_length()-1
        thresh=bits-pref[budget-1]
        for m in by[e]:
            if thresh>1 and (m&unc).bit_count()<thresh: continue
            if dfs(unc&~m,budget-1): return True
        if budget>prev: memo[unc]=budget
        return False
    for k in range(lb,ub):
        if dfs(full,k): return forced+k
    return forced+ub
def main():
    inp=os.environ.get('MAKEFUN_INPUT_DIR','/input'); outp=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
    name=os.listdir(inp)[0]; data=open(os.path.join(inp,name),'rb').read()
    it=iter(map(int,data.split()))
    try: T=next(it)
    except StopIteration: T=0
    ans=[]
    for idx in range(T):
        U=next(it);M=next(it);masks=[]
        for _ in range(M):
            k=next(it);m=0
            for _ in range(k): m|=1<<next(it)
            masks.append(m)
        ans.append(str(solve_instance(U,masks,idx)))
    os.makedirs(outp,exist_ok=True)
    open(os.path.join(outp,name[:-2]+'out'),'w').write('\n'.join(ans)+('\n' if ans else ''))
if __name__=='__main__': main()
