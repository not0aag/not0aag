// Command waves claps once in a street plan and writes the pressure, frame by frame, as raw
// little-endian float32. White pixels in the plan are buildings. The solver is echo-lab's.
//
//	go run . -cell 0.125 -freq 95 -sx 838 -sy 340 -every 12 -frames 60 plan.png out.f32
package main

import (
	"bufio"
	"encoding/binary"
	"flag"
	"fmt"
	"image/png"
	"log"
	"os"

	"github.com/not0aag/echo-lab/wave"
)

const margin = 40 // absorbing cells outside the picture, so nothing comes back off its edge

func main() {
	log.SetFlags(0)
	cell := flag.Float64("cell", 0.125, "cell size, m")
	freq := flag.Float64("freq", 95, "peak frequency of the clap, Hz")
	sx := flag.Int("sx", 0, "column of the clap")
	sy := flag.Int("sy", 0, "row of the clap")
	every := flag.Int("every", 12, "steps between frames")
	frames := flag.Int("frames", 60, "frames to write")
	flag.Parse()

	in, err := os.Open(flag.Arg(0))
	if err != nil {
		log.Fatal(err)
	}
	plan, err := png.Decode(in)
	if err != nil {
		log.Fatal(err)
	}
	w, h := plan.Bounds().Dx(), plan.Bounds().Dy()
	nx, ny := w+2*margin, h+2*margin
	g, err := wave.New[float32](nx, ny, *cell, wave.Options{PML: margin - 4})
	if err != nil {
		log.Fatal(err)
	}
	for y := range h {
		for x := range w {
			if v, _, _, _ := plan.At(x, y).RGBA(); v > 0x7fff {
				g.SetSolid(x+margin, y+margin, true)
			}
		}
	}

	out, err := os.Create(flag.Arg(1))
	if err != nil {
		log.Fatal(err)
	}
	buf := bufio.NewWriterSize(out, 1<<20)
	clap := wave.Ricker(*freq, 1.2 / *freq)
	p := make([]float32, nx*ny)
	for step := range *every * *frames {
		g.Inject(*sx+margin, *sy+margin, float32(clap(g.Time())))
		g.Step()
		if (step+1)%*every != 0 {
			continue
		}
		p = g.Pressure(p)
		for y := margin; y < margin+h; y++ {
			if err := binary.Write(buf, binary.LittleEndian, p[y*nx+margin:y*nx+margin+w]); err != nil {
				log.Fatal(err)
			}
		}
	}
	if err := buf.Flush(); err != nil {
		log.Fatal(err)
	}
	if err := out.Close(); err != nil {
		log.Fatal(err)
	}
	fmt.Printf("%d frames, %.0f ms of sound over %.0f by %.0f m\n",
		*frames, 1e3*g.Time(), float64(w)**cell, float64(h)**cell)
}
