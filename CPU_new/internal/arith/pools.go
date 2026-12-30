package arith

import (
	"math/bits"
	"sync"
	"sync/atomic"
)

const (
	largeWordMinExclusive = 16 << 20
	largeWordMaxLimbs     = 512 << 20
	largeWordPoolEnabled  = bits.UintSize == 64
)

var (
	wordSizes = [...]int{
		64, 256, 1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216,
	}
	largeWordSizes = [...]int{
		20 << 20, 24 << 20, 28 << 20, 32 << 20,
		40 << 20, 48 << 20, 56 << 20, 64 << 20,
		80 << 20, 96 << 20, 112 << 20, 128 << 20,
		160 << 20, 192 << 20, 224 << 20, 256 << 20,
		320 << 20, 384 << 20, 448 << 20, 512 << 20,
	}
	fermatSizes = [...]int{
		32, 128, 512, 2048, 8192, 32768, 131072, 524288, 2097152,
	}
	sliceSizes = [...]int{
		8, 16, 32, 64, 128, 256, 512, 1024,
		2048, 4096, 8192, 16384, 32768, 65536, 131072, 262144,
	}
	bumpTierCaps = [...]int{
		4096, 65536, 1048576, 16777216,
	}
)

var noopRelease = func() {}

// bucketIndex returns the smallest index i in sizes such that sizes[i] >= size,
// 0 when size <= sizes[0], or -1 when sizes is empty or size exceeds the
// largest bucket. Pure int arithmetic avoids unsigned conversion issues.
func bucketIndex(sizes []int, size int) int {
	if len(sizes) == 0 || size > sizes[len(sizes)-1] {
		return -1
	}
	if size <= sizes[0] {
		return 0
	}
	lo, hi := 0, len(sizes)-1
	for lo < hi {
		mid := lo + (hi-lo)/2
		if sizes[mid] < size {
			lo = mid + 1
		} else {
			hi = mid
		}
	}
	return lo
}

type largeWordHintEntry struct {
	id    uint64
	limbs int
}

type scratchPools struct {
	wordPools      [len(wordSizes)]sync.Pool
	largeWordPools [len(largeWordSizes)]sync.Pool
	fermatPools    [len(fermatSizes)]sync.Pool

	largeWordHintMu     sync.Mutex
	largeWordHintNextID uint64
	largeWordHints      []largeWordHintEntry
	largeWordHintCap    atomic.Int64

	warmMu             sync.Mutex
	warmedProductLimbs atomic.Int64
	prevWarmWordIdx    int
	prevWarmFermatIdx  int
	prevWarmBufs       int
	wordMissCount      atomic.Uint64
}

func newScratchPools() *scratchPools {
	return &scratchPools{
		prevWarmWordIdx:   -1,
		prevWarmFermatIdx: -1,
	}
}

func (p *scratchPools) largeBucketIndex(size int) int {
	if !largeWordPoolEnabled || size <= largeWordMinExclusive || size > largeWordMaxLimbs {
		return -1
	}
	return bucketIndex(largeWordSizes[:], size)
}

func (p *scratchPools) acquireFromPool(pool *sync.Pool, bucketSize, reqSize int, zero bool) (sp *[]uint64, s []uint64) {
	if raw := pool.Get(); raw != nil {
		if ptr, ok := raw.(*[]uint64); ok && ptr != nil {
			s = (*ptr)[:reqSize]
			if zero {
				clear(s)
			}
			*ptr = s
			return ptr, s
		}
	}
	miss := make([]uint64, bucketSize)[:reqSize]
	return &miss, miss
}

func (p *scratchPools) applyLargeHint(size int) int {
	if !largeWordPoolEnabled || size <= largeWordMinExclusive || size > largeWordMaxLimbs {
		return size
	}
	hint := p.largeWordHintCap.Load()
	for _, sz := range largeWordSizes {
		if int64(sz) == hint && sz > size {
			return sz
		}
	}
	return size
}

func (p *scratchPools) acquireWordSlicePtrInternal(size int, zero bool) (sp *[]uint64, s []uint64) {
	if size <= 0 {
		return nil, nil
	}
	if idx := bucketIndex(wordSizes[:], size); idx >= 0 {
		return p.acquireFromPool(&p.wordPools[idx], wordSizes[idx], size, zero)
	}
	reqSize := p.applyLargeHint(size)
	if lIdx := p.largeBucketIndex(reqSize); lIdx >= 0 {
		return p.acquireFromPool(&p.largeWordPools[lIdx], largeWordSizes[lIdx], size, zero)
	}
	return nil, make([]uint64, size)
}

func (p *scratchPools) acquireWordSlicePtr(size int) (sp *[]uint64, s []uint64) {
	return p.acquireWordSlicePtrInternal(size, true)
}

func (p *scratchPools) acquireWordSliceUnsafePtr(size int) (sp *[]uint64, s []uint64) {
	return p.acquireWordSlicePtrInternal(size, false)
}

func (p *scratchPools) releaseWordSlicePtr(sp *[]uint64) {
	if p == nil || sp == nil {
		return
	}
	s := *sp
	if s == nil {
		return
	}
	c := cap(s)
	if idx := bucketIndex(wordSizes[:], c); idx >= 0 && wordSizes[idx] == c {
		*sp = s[:c]
		p.wordPools[idx].Put(sp)
		return
	}
	if lIdx := p.largeBucketIndex(c); lIdx >= 0 && largeWordSizes[lIdx] == c {
		*sp = s[:c]
		p.largeWordPools[lIdx].Put(sp)
		return
	}
	p.wordMissCount.Add(1)
}

func (p *scratchPools) reserveLargeCap(productLimbs int) func() {
	if p == nil || !largeWordPoolEnabled || productLimbs <= largeWordMinExclusive {
		return noopRelease
	}
	if productLimbs > largeWordMaxLimbs {
		productLimbs = largeWordMaxLimbs
	}
	idx := p.largeBucketIndex(productLimbs)
	if idx < 0 {
		return noopRelease
	}
	bucketCap := largeWordSizes[idx]

	p.largeWordHintMu.Lock()
	p.largeWordHintNextID++
	id := p.largeWordHintNextID
	p.largeWordHints = append(p.largeWordHints, largeWordHintEntry{id: id, limbs: bucketCap})
	p.recomputeLargeHintLocked()
	p.largeWordHintMu.Unlock()

	var released atomic.Bool
	return func() {
		if !released.CompareAndSwap(false, true) {
			return
		}
		p.largeWordHintMu.Lock()
		for i, e := range p.largeWordHints {
			if e.id == id {
				last := len(p.largeWordHints) - 1
				p.largeWordHints[i] = p.largeWordHints[last]
				p.largeWordHints = p.largeWordHints[:last]
				break
			}
		}
		p.recomputeLargeHintLocked()
		p.largeWordHintMu.Unlock()
	}
}

func (p *scratchPools) recomputeLargeHintLocked() {
	maxCap := 0
	for _, e := range p.largeWordHints {
		if e.limbs > maxCap {
			maxCap = e.limbs
		}
	}
	p.largeWordHintCap.Store(int64(maxCap))
}

func (p *scratchPools) purgeLargePools() {
	if p == nil {
		return
	}
	for i := range p.largeWordPools {
		for p.largeWordPools[i].Get() != nil {
		}
	}
}

func (p *scratchPools) drain() {
	if p == nil {
		return
	}
	for i := range p.wordPools {
		for p.wordPools[i].Get() != nil {
		}
	}
	p.purgeLargePools()
	for i := range p.fermatPools {
		for p.fermatPools[i].Get() != nil {
		}
	}
}

func warmBufferCountForLimbs(productLimbs int) int {
	switch {
	case productLimbs >= 1_000_000:
		return 6
	case productLimbs >= 100_000:
		return 5
	case productLimbs >= 10_000:
		return 4
	default:
		return 2
	}
}

func warmDelta(prevIdx, newIdx, prevBufs, newBufs int) int {
	if newIdx < 0 {
		return 0
	}
	if newIdx != prevIdx {
		return newBufs
	}
	if newBufs > prevBufs {
		return newBufs - prevBufs
	}
	return 0
}

func (p *scratchPools) warmForProductLimbs(productLimbs int) {
	if p == nil || productLimbs <= 0 {
		return
	}
	req := int64(productLimbs)
	if p.warmedProductLimbs.Load() >= req {
		return
	}

	p.warmMu.Lock()
	defer p.warmMu.Unlock()

	if p.warmedProductLimbs.Load() >= req {
		return
	}

	newBufs := warmBufferCountForLimbs(productLimbs)

	wordReq := min(productLimbs, wordSizes[len(wordSizes)-1])
	wordIdx := bucketIndex(wordSizes[:], wordReq)
	if cnt := warmDelta(p.prevWarmWordIdx, wordIdx, p.prevWarmBufs, newBufs); cnt > 0 {
		for range cnt {
			s := make([]uint64, wordSizes[wordIdx])
			p.wordPools[wordIdx].Put(&s)
		}
	}

	fermatReq := min(max(productLimbs/8, 32), fermatSizes[len(fermatSizes)-1])
	fermatIdx := bucketIndex(fermatSizes[:], fermatReq)
	if cnt := warmDelta(p.prevWarmFermatIdx, fermatIdx, p.prevWarmBufs, newBufs); cnt > 0 {
		for range cnt {
			s := make([]uint64, fermatSizes[fermatIdx])
			p.fermatPools[fermatIdx].Put(&s)
		}
	}

	p.prevWarmWordIdx = wordIdx
	p.prevWarmFermatIdx = fermatIdx
	p.prevWarmBufs = newBufs
	p.warmedProductLimbs.Store(req)
}
