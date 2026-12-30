// Command gifpack writes a small GIF from palette frames.
//
//	gifpack -w 846 -h 340 -loss 6 -delays 6,6,6 frames.raw palette.raw out.gif
//
// frames.raw holds one byte per pixel, frame after frame; palette.raw holds 255 RGB colours.
// Two things keep the file small. A pixel that is already right on screen is left out, and the
// LZW search may pick a colour up to -loss away from the true one if that makes a longer match.
package main

import (
	"bytes"
	"encoding/binary"
	"flag"
	"fmt"
	"log"
	"os"
	"strconv"
	"strings"
)

const clear = 255 // palette slot for "leave this pixel alone"

func main() {
	log.SetFlags(0)
	w := flag.Int("w", 0, "width")
	h := flag.Int("h", 0, "height")
	loss := flag.Float64("loss", 0, "largest colour error, as a distance in RGB")
	delays := flag.String("delays", "", "hundredths of a second per frame, comma separated")
	flag.Parse()
	raw, err := os.ReadFile(flag.Arg(0))
	check(err)
	pal, err := os.ReadFile(flag.Arg(1))
	check(err)
	pal = append(pal, make([]byte, 768-len(pal))...)
	far := distances(pal)
	limit := int32(*loss * *loss)

	n := *w * *h
	frames := len(raw) / n
	wait := strings.Split(*delays, ",")
	canvas := make([]byte, n)
	var out bytes.Buffer
	out.WriteString("GIF89a")
	binary.Write(&out, binary.LittleEndian, []uint16{uint16(*w), uint16(*h)})
	out.Write([]byte{0xf7, 0, 0})
	out.Write(pal)
	out.WriteString("\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00")
	for f := range frames {
		want := raw[f*n : (f+1)*n]
		x0, y0, x1, y1 := box(want, canvas, *w, *h, far, limit, f == 0)
		cs, err := strconv.Atoi(wait[f])
		check(err)
		see := byte(1)
		if f == 0 {
			see = 0 // the first frame covers everything
			if bytes.IndexByte(want, clear) >= 0 {
				log.Fatal("colour 255 is reserved")
			}
		}
		out.Write([]byte{0x21, 0xf9, 4, 1<<2 | see, byte(cs), byte(cs >> 8), clear, 0})
		out.WriteByte(0x2c)
		binary.Write(&out, binary.LittleEndian, []uint16{uint16(x0), uint16(y0), uint16(x1 - x0), uint16(y1 - y0)})
		out.WriteByte(0)
		bw := x1 - x0
		part, seen := make([]byte, 0, bw*(y1-y0)), make([]byte, 0, bw*(y1-y0))
		for y := y0; y < y1; y++ {
			part = append(part, want[y**w+x0:y**w+x1]...)
			seen = append(seen, canvas[y**w+x0:y**w+x1]...)
		}
		data := pack(part, seen, far, limit, f == 0)
		for y := y0; y < y1; y++ {
			copy(canvas[y**w+x0:], seen[(y-y0)*bw:(y-y0+1)*bw])
		}
		out.WriteByte(8)
		for b := data; len(b) > 0; {
			k := min(len(b), 255)
			out.WriteByte(byte(k))
			out.Write(b[:k])
			b = b[k:]
		}
		out.WriteByte(0)
	}
	out.WriteByte(0x3b)
	check(os.WriteFile(flag.Arg(2), out.Bytes(), 0o644))
	fmt.Printf("%s: %d frames of %dx%d, %d KB\n", flag.Arg(2), frames, *w, *h, out.Len()/1024)
}

// distances is the squared RGB distance between every pair of palette colours. Errors in the dark
// are easier to see, so they count for up to three times as much.
func distances(pal []byte) *[256][256]int32 {
	var d [256][256]int32
	for a := range 256 {
		for b := range 256 {
			sum, top := 0.0, 0.0
			for c := range 3 {
				p, q := float64(pal[3*a+c]), float64(pal[3*b+c])
				sum += (p - q) * (p - q)
				top = max(top, p, q)
			}
			weight := 3 - 2*min(1, top/140)
			d[a][b] = int32(sum * weight * weight)
		}
	}
	return &d
}

// box is the smallest rectangle holding every pixel that has to change.
func box(want, canvas []byte, w, h int, far *[256][256]int32, limit int32, all bool) (x0, y0, x1, y1 int) {
	if all {
		return 0, 0, w, h
	}
	x0, y0 = w, h
	for y := range h {
		for x := range w {
			if far[want[y*w+x]][canvas[y*w+x]] > limit {
				x0, x1 = min(x0, x), max(x1, x+1)
				y0, y1 = min(y0, y), max(y1, y+1)
			}
		}
	}
	if x1 == 0 {
		return 0, 0, 1, 1
	}
	return x0, y0, x1, y1
}

// node is one LZW code: a pixel added to the string that its parent stands for.
type node struct {
	pixel                 byte
	parent, child, sister int16
}

// pack LZW-codes want and updates seen to what the frame will leave on screen.
func pack(want, seen []byte, far *[256][256]int32, limit int32, first bool) []byte {
	var out bytes.Buffer
	var bits uint64
	var have uint
	put := func(code int16, size uint) {
		bits |= uint64(code) << have
		have += size
		for ; have >= 8; have -= 8 {
			out.WriteByte(byte(bits))
			bits >>= 8
		}
	}
	const reset, end = 256, 257
	tree := make([]node, 4096)
	next, size := int16(258), uint(9)
	wipe := func() {
		for i := range 256 {
			tree[i] = node{pixel: byte(i), child: -1, sister: -1}
		}
		next, size = 258, 9
	}
	wipe()
	put(reset, 9)

	var best int16
	var bestEnd int
	var bestErr int32
	cost := func(p byte, at int) int32 {
		if p == clear {
			if first {
				return limit + 1
			}
			return far[seen[at]][want[at]]
		}
		return far[p][want[at]]
	}
	var walk func(code int16, at int, err int32)
	walk = func(code int16, at int, err int32) {
		if at > bestEnd || at == bestEnd && err < bestErr {
			best, bestEnd, bestErr = code, at, err
		}
		if at == len(want) {
			return
		}
		for c := tree[code].child; c >= 0; c = tree[c].sister {
			if e := cost(tree[c].pixel, at); e <= limit {
				walk(c, at+1, err+e)
			}
		}
	}

	open := int16(-1)
	var line []byte
	for at := 0; at < len(want); {
		best, bestEnd, bestErr = -1, at, 0
		start := want[at]
		if !first && far[seen[at]][want[at]] <= limit {
			start = clear
		}
		walk(int16(start), at+1, 0)
		if start == clear {
			walk(int16(want[at]), at+1, 0)
		}
		// Follow the chosen string back out into pixels.
		line = spell(tree, best)
		for k, p := range line {
			if p != clear {
				seen[at+k] = p
			}
		}
		if open >= 0 {
			up := tree[open].parent
			tree[open].pixel, tree[open].sister = line[0], tree[up].child
			tree[up].child = open
			open = -1
		}
		put(best, size)
		at = bestEnd
		if at == len(want) {
			break
		}
		if next < 4096 {
			// The new string is this one plus the first pixel of the next, not chosen yet.
			tree[next] = node{parent: best, child: -1}
			open = next
			if next == 1<<size && size < 12 {
				size++
			}
			next++
		} else {
			put(reset, size)
			wipe()
		}
	}
	put(end, size)
	if have > 0 {
		out.WriteByte(byte(bits))
	}
	return out.Bytes()
}

func spell(tree []node, code int16) []byte {
	var b []byte
	for ; code >= 258; code = tree[code].parent {
		b = append(b, tree[code].pixel)
	}
	b = append(b, tree[code].pixel)
	for i, j := 0, len(b)-1; i < j; i, j = i+1, j-1 {
		b[i], b[j] = b[j], b[i]
	}
	return b
}

func check(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
