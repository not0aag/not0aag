<p align="center">
  <a href="https://www.alengeorge.me"><img src="img/sunset.png" alt="Alen George, lettered in a setting sun over the sea. Pixel art of a beach at dusk, with a large fishing net standing in the water and coconut palms on the sand." width="800"></a>
</p>

I'm a software engineer at a bank in Toronto. Most days I fix things that break in tools
customers rely on, and that code is private, so this page is my own projects.

Outside work I build simulators and small tools, mostly in Rust, and I check each one against
something it didn't produce, like NASA's eclipse tables, `du`, or bugs I planted in my own Raft
cluster. I also write Python, TypeScript, Kotlin and Go when a project needs them.

[alengeorge.me](https://www.alengeorge.me) · [LinkedIn](https://www.linkedin.com/in/alenaijugeorge) · [Try five of these in your browser](https://not0aag.github.io/try/)

### Simulators and solvers

- [echo-lab](https://github.com/not0aag/echo-lab) works out how sound moves through a street, in Go
  with no dependencies: every echo off a wall, the part that bends round a corner, and what the
  air absorbs. All 63 echoes in a test room match a separate numpy model, and it can load real
  buildings from OpenStreetMap.
- [umbra](https://github.com/not0aag/umbra) predicts solar eclipses from NASA JPL's
  binary ephemeris, in Rust. Its 2017 path of totality lands within 0.13 km of NASA's table. [Try it](https://not0aag.github.io/try/umbra).
- [everything-is-fine](https://github.com/not0aag/everything-is-fine) runs a Raft cluster in Rust
  on a fake clock, with bugs I can switch on. 10,000 clusters run in 3.9 s, and every failure replays
  from one seed. [Try it](https://not0aag.github.io/try/everything-is-fine).
- [missed-it](https://github.com/not0aag/missed-it) plans bus trips on a real
  timetable in Rust, then rides each plan 2,000 times through simulated delays to see which transfers
  you actually make. [Try it](https://not0aag.github.io/try/missed-it).
- [caustics](https://github.com/not0aag/caustics) designs a clear acrylic slab whose
  surface bends sunlight into a chosen picture, then traces millions of rays to check it
  (SSIM 0.988). [Try it](https://not0aag.github.io/try/caustics).

### Tools and apps

- [where-did-my-disk-go](https://github.com/not0aag/where-did-my-disk-go) snapshots a
  directory tree as content-defined chunks and shows which bytes are new, freed or moved. Scans a
  warm `/usr` at 3 GiB/s.
- [deja-view](https://github.com/not0aag/deja-view) finds crops, screenshots and
  captioned copies in a photo folder. 85% of copy pairs found, where a perceptual hash finds 20%. [Try it](https://not0aag.github.io/try/deja-view).
- [VisualTaste](https://github.com/not0aag/VisualTaste) learns your taste in images from swipes
  and explains each pick. Python and PyTorch, with a React front end. Seven recommenders compared on simulated
  users.
- [BenchFinder](https://github.com/not0aag/benchfinder) maps public benches, in TypeScript and
  Expo. Map tiles are built inside PostGIS, and every access rule is tested both ways.
- [GOSpot](https://github.com/not0aag/GOSpot) shows live parking counts for GO stations on the
  Lakeshore West line. An Android app in Kotlin, built with two classmates.

<sub>The picture at the top is drawn by <a href="scripts/draw.py">scripts/draw.py</a>, in the same palette and pixel font as my site.</sub>
