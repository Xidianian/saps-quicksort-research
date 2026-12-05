
"""Quicksort pivot-selection study -- implementations, generators, adversary.
Primary metric: counted key comparisons (machine-independent); swaps and
wall time secondary. All quicksort variants share the same insertion-sort
cutoff (CUTOFF) for fairness."""
import sys, math, random, time

sys.setrecursionlimit(3000000)
CUTOFF = 24
_ctr = [0, 0]  # [comparisons, swaps]

def reset():
    _ctr[0] = 0; _ctr[1] = 0
def ncmp(): return _ctr[0]
def nswp(): return _ctr[1]

def cmp(a, b):
    _ctr[0] += 1
    return -1 if a < b else (1 if a > b else 0)

def _swap(a, i, j):
    if i != j:
        _ctr[1] += 1
        a[i], a[j] = a[j], a[i]

def insertion_sort(a, lo, hi):
    for i in range(lo + 1, hi + 1):
        x = a[i]; j = i - 1
        while j >= lo:
            _ctr[0] += 1
            if a[j] > x:
                a[j + 1] = a[j]; j -= 1
            else:
                break
        a[j + 1] = x

def heapsort(a, lo, hi):
    n = hi - lo + 1
    def sift(root, end):
        while True:
            child = 2 * root + 1
            if child > end: break
            if child + 1 <= end and cmp(a[lo + child], a[lo + child + 1]) < 0:
                child += 1
            if cmp(a[lo + root], a[lo + child]) < 0:
                _swap(a, lo + root, lo + child); root = child
            else:
                break
    for root in range(n // 2 - 1, -1, -1):
        sift(root, n - 1)
    for end in range(n - 1, 0, -1):
        _swap(a, lo, lo + end)
        sift(0, end - 1)

def _lomuto(a, lo, hi):
    i = lo
    for j in range(lo + 1, hi + 1):
        if cmp(a[j], a[lo]) < 0:
            i += 1; _swap(a, i, j)
    _swap(a, lo, i)
    return i

def _med3_to_front(a, lo, hi):
    mid = (lo + hi) // 2
    if cmp(a[mid], a[lo]) < 0: _swap(a, mid, lo)
    if cmp(a[hi], a[mid]) < 0: _swap(a, hi, mid)
    if cmp(a[mid], a[lo]) < 0: _swap(a, mid, lo)
    _swap(a, lo, mid)  # median now at lo

def _sample_median_to_front(a, lo, hi, s):
    """Median of s evenly spaced elements moved to a[lo]."""
    n = hi - lo + 1
    idx = [lo + (k * (n - 1)) // (s - 1) for k in range(s)]
    pairs = [[a[i], i] for i in idx]
    for i in range(1, s):  # insertion sort on the sample (comparisons counted)
        x = pairs[i]; j = i - 1
        while j >= 0 and cmp(pairs[j][0], x[0]) > 0:
            pairs[j + 1] = pairs[j]; j -= 1
        pairs[j + 1] = x
    _swap(a, lo, pairs[s // 2][1])

def _dnf(a, lo, hi, pivot):
    """Three-way (Dutch National Flag) partition; equals end in [lt, gt]."""
    lt, i, gt = lo, lo, hi
    while i <= gt:
        c = cmp(a[i], pivot)
        if c < 0:
            _swap(a, lt, i); lt += 1; i += 1
        elif c > 0:
            _swap(a, i, gt); gt -= 1
        else:
            i += 1
    return lt, gt

def _depth_limit(n0):
    return 2 * int(math.log2(n0)) + 2

# ---------------- quicksort variants ----------------
def qs_first(a, lo, hi, depth=0, limit=0):
    while hi - lo + 1 > CUTOFF:
        p = _lomuto(a, lo, hi)
        if p - lo < hi - p:
            qs_first(a, lo, p - 1); lo = p + 1
        else:
            qs_first(a, p + 1, hi); hi = p - 1
    if hi > lo: insertion_sort(a, lo, hi)

def qs_med3(a, lo, hi, depth=0, limit=0):
    while hi - lo + 1 > CUTOFF:
        _med3_to_front(a, lo, hi)
        p = _lomuto(a, lo, hi)
        if p - lo < hi - p:
            qs_med3(a, lo, p - 1); lo = p + 1
        else:
            qs_med3(a, p + 1, hi); hi = p - 1
    if hi > lo: insertion_sort(a, lo, hi)

def qs_ninther(a, lo, hi, depth=0, limit=0):
    while hi - lo + 1 > CUTOFF:
        _sample_median_to_front(a, lo, hi, 9)
        p = _lomuto(a, lo, hi)
        if p - lo < hi - p:
            qs_ninther(a, lo, p - 1); lo = p + 1
        else:
            qs_ninther(a, p + 1, hi); hi = p - 1
    if hi > lo: insertion_sort(a, lo, hi)

def qs_introsort(a, lo, hi, depth, limit):
    while hi - lo + 1 > CUTOFF:
        if depth > limit:
            heapsort(a, lo, hi); return
        _med3_to_front(a, lo, hi)
        p = _lomuto(a, lo, hi)
        if p - lo < hi - p:
            qs_introsort(a, lo, p - 1, depth + 1, limit); lo = p + 1
        else:
            qs_introsort(a, p + 1, hi, depth + 1, limit); hi = p - 1
        depth += 1
    if hi > lo: insertion_sort(a, lo, hi)

def qs_pdq_lite(a, lo, hi, depth, limit, bad):
    """Simplified pdqsort: ninther pivot, bad-partition counter,
    pattern-breaking rotation, heapsort fallback."""
    was_bad = False
    while hi - lo + 1 > CUTOFF:
        if depth > limit or bad[0] > limit:
            heapsort(a, lo, hi); return
        if was_bad:  # break pattern BEFORE pivot sampling/partitioning
            mid = (lo + hi) // 2
            a[lo], a[mid], a[hi] = a[mid], a[hi], a[lo]
            was_bad = False
        _sample_median_to_front(a, lo, hi, 9)
        p = _lomuto(a, lo, hi)
        l, r = p - lo, hi - p
        if min(l, r) * 8 < hi - lo + 1:
            bad[0] += 1
            was_bad = True
        if l < r:
            qs_pdq_lite(a, lo, p - 1, depth + 1, limit, bad); lo = p + 1
        else:
            qs_pdq_lite(a, p + 1, hi, depth + 1, limit, bad); hi = p - 1
        depth += 1
    if hi > lo: insertion_sort(a, lo, hi)

def qs_saps(a, lo, hi, depth, limit, info):
    """Proposed: Structure-Aware Adaptive Pivot Selection.
    Pilot of 9 evenly spaced elements; signals:
      mono  -> ascending/descending structure => grow sample to 63
      dup   >= 3/8 equal adjacent pairs        => three-way partition
    Introspective depth guard => O(n log n) worst case."""
    while hi - lo + 1 > CUTOFF:
        if depth > limit:
            heapsort(a, lo, hi); info['fallback'] += 1; return
        n = hi - lo + 1
        s0 = min(9, n)
        pilot = [lo + (k * (n - 1)) // (s0 - 1) for k in range(s0)]
        asc = 0; dup = 0
        for k in range(s0 - 1):
            c = cmp(a[pilot[k]], a[pilot[k + 1]])
            if c < 0: asc += 1
            elif c == 0: dup += 1
        if dup >= 3:
            vals = sorted(a[i] for i in pilot)
            lt, gt = _dnf(a, lo, hi, vals[s0 // 2])
            info['three_way'] += 1
            l, r = lt - lo, hi - gt
            if l == 0 or r == 0:
                if l == 0 and r == 0: break
                # one side empty: continue on the other without deep recursion
            if l + r == 0:
                break
            if l < r:
                qs_saps(a, lo, lt - 1, depth + 1, limit, info); lo = gt + 1
            else:
                qs_saps(a, gt + 1, hi, depth + 1, limit, info); hi = lt - 1
            depth += 1
            continue
        if asc >= 7 or asc <= 1:
            _sample_median_to_front(a, lo, hi, min(63, n))
            info['grown'] += 1
        else:
            _sample_median_to_front(a, lo, hi, s0)
        p = _lomuto(a, lo, hi)
        if p - lo < hi - p:
            qs_saps(a, lo, p - 1, depth + 1, limit, info); lo = p + 1
        else:
            qs_saps(a, p + 1, hi, depth + 1, limit, info); hi = p - 1
        depth += 1
    if hi > lo: insertion_sort(a, lo, hi)

def dual_pivot(a, lo, hi, depth=0, limit=0):
    while hi - lo + 1 > CUTOFF:
        if cmp(a[lo], a[hi]) > 0: _swap(a, lo, hi)
        p, q = a[lo], a[hi]
        i, j, k = lo + 1, hi - 1, lo + 1
        while k <= j:
            if cmp(a[k], p) < 0:
                _swap(a, k, i); i += 1
            elif cmp(a[k], q) > 0:
                while j > k and cmp(a[j], q) > 0:
                    j -= 1
                _swap(a, k, j); j -= 1
                if cmp(a[k], p) < 0:
                    _swap(a, k, i); i += 1
            k += 1
        i -= 1; j += 1
        _swap(a, lo, i); _swap(a, hi, j)
        lsize, msize, rsize = i - lo, j - i - 1, hi - j
        if rsize >= lsize and rsize >= msize:
            dual_pivot(a, lo, i - 1); dual_pivot(a, i + 1, j - 1); lo = j + 1
        elif lsize >= msize:
            dual_pivot(a, i + 1, j - 1); dual_pivot(a, j + 1, hi); hi = i - 1
        else:
            dual_pivot(a, lo, i - 1); dual_pivot(a, j + 1, hi)
            lo, hi = i + 1, j - 1
    if hi > lo: insertion_sort(a, lo, hi)

# ---------------- McIlroy gas adversary ----------------
def make_killer(n):
    """Generate an input that drives Lomuto median-of-3 quicksort to
    Theta(n^2) comparisons (McIlroy's gas/adversary method, 1999)."""
    val = [None] * n
    st = {'nsolid': 0, 'cand': None}
    def freeze(i):
        val[i] = st['nsolid']; st['nsolid'] += 1
    def acmp(x, y):
        if val[x] is None and val[y] is None:
            if x == st['cand']: freeze(y)
            else: freeze(x)
        if val[x] is None:
            st['cand'] = x; return 1
        if val[y] is None:
            st['cand'] = y; return -1
        return -1 if val[x] < val[y] else (1 if val[x] > val[y] else 0)
    def med3_proxy(a, lo, hi):
        while hi - lo + 1 > CUTOFF:
            mid = (lo + hi) // 2
            if acmp(a[mid], a[lo]) < 0: a[mid], a[lo] = a[lo], a[mid]
            if acmp(a[hi], a[mid]) < 0: a[hi], a[mid] = a[mid], a[hi]
            if acmp(a[mid], a[lo]) < 0: a[mid], a[lo] = a[lo], a[mid]
            a[lo], a[mid] = a[mid], a[lo]
            i = lo
            for j in range(lo + 1, hi + 1):
                if acmp(a[j], a[lo]) < 0:
                    i += 1; a[i], a[j] = a[j], a[i]
            a[lo], a[i] = a[i], a[lo]
            p = i
            if p - lo < hi - p:
                med3_proxy(a, lo, p - 1); lo = p + 1
            else:
                med3_proxy(a, p + 1, hi); hi = p - 1
    med3_proxy(list(range(n)), 0, n - 1)
    for i in range(n):
        if val[i] is None:
            freeze(i)
    return val

# ---------------- input generators ----------------
def gen(dist, n, rng):
    if dist == 'random':        a = list(range(n)); rng.shuffle(a); return a
    if dist == 'sorted':        return list(range(n))
    if dist == 'reversed':      return list(range(n, 0, -1))
    if dist == 'nearly_sorted':
        a = list(range(n))
        for _ in range(max(1, n // 100)):
            i = rng.randrange(n); j = rng.randrange(n)
            a[i], a[j] = a[j], a[i]
        return a
    if dist == 'organ_pipe':    return [min(i, n - 1 - i) for i in range(n)]
    if dist == 'sawtooth':      return [i % 256 for i in range(n)]
    if dist == 'sqrt_dup':      return [rng.randrange(max(2, int(n ** 0.5))) for _ in range(n)]
    if dist == 'all_equal':     return [7] * n
    raise ValueError(dist)

DISTS = ['random', 'sorted', 'reversed', 'nearly_sorted',
         'organ_pipe', 'sawtooth', 'sqrt_dup', 'all_equal']

def run_algo(name, data):
    """Returns (comparisons, swaps, seconds). data is consumed (copy passed in)."""
    a = data
    reset()
    t0 = time.perf_counter()
    n0 = len(a)
    if name == 'first':       qs_first(a, 0, n0 - 1)
    elif name == 'med3':      qs_med3(a, 0, n0 - 1)
    elif name == 'ninther':   qs_ninther(a, 0, n0 - 1)
    elif name == 'introsort': qs_introsort(a, 0, n0 - 1, 0, _depth_limit(n0))
    elif name == 'pdq_lite':  qs_pdq_lite(a, 0, n0 - 1, 0, _depth_limit(n0), [0])
    elif name == 'saps':
        info = {'grown': 0, 'three_way': 0, 'fallback': 0}
        qs_saps(a, 0, n0 - 1, 0, _depth_limit(n0), info)
        global LAST_INFO
        LAST_INFO = info
    elif name == 'dual_pivot': dual_pivot(a, 0, n0 - 1)
    else: raise ValueError(name)
    dt = time.perf_counter() - t0
    return ncmp(), nswp(), dt

LAST_INFO = {}
