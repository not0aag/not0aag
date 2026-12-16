<p align="center">
  <a href="https://www.alengeorge.me"><img src="img/sunset.png" alt="Alen George, lettered in a setting sun over the sea. Pixel art of a beach at dusk, with a large fishing net standing in the water and coconut palms on the sand." width="800"></a>
</p>

I write software at a bank in Toronto, mostly fixing things that break in tools customers rely
on. That code is private, so this page is about what I build on my own time: simulators and
small tools, mostly in Rust, each one checked against something it didn't produce.

My site is [alengeorge.me](https://www.alengeorge.me) and I'm on
[LinkedIn](https://www.linkedin.com/in/alenaijugeorge). Five of the projects below also run in
your browser, at [not0aag.github.io/try](https://not0aag.github.io/try/), built with Angular and
the Rust code compiled to WebAssembly.

<table>
<tr>
<td width="264"><a href="https://github.com/not0aag/echo-lab"><img src="img/plate-echo-lab.png" width="264" alt="echo-lab: a street seen from above, with sound paths from a busker to a listener bouncing between the building fronts on both sides."></a></td>
<td><a href="https://github.com/not0aag/echo-lab"><b>echo-lab</b></a><br>
Follows sound down a street, every echo off a wall and the sound that bends round corners, and loads real buildings from OpenStreetMap.<br>
Go with only the standard library, plus a TypeScript page that plays the result through Web Audio.</td>
</tr>
<tr>
<td width="264"><a href="https://github.com/not0aag/umbra"><img src="img/plate-umbra.png" width="264" alt="umbra: the sun drawn five times as it climbs a dusk sky, with the dark moon sliding across it from a small bite to totality and back out."></a></td>
<td><a href="https://github.com/not0aag/umbra"><b>umbra</b></a> &nbsp; <a href="https://not0aag.github.io/try/umbra">try it in your browser</a><br>
Predicts solar eclipses from NASA JPL's binary ephemeris. Its 2017 path of totality lands within 0.13 km of NASA's table.<br>
Rust, with rayon to draw the eclipse maps in parallel, plus serde and clap.</td>
</tr>
<tr>
<td width="264"><a href="https://github.com/not0aag/everything-is-fine"><img src="img/plate-everything-is-fine.png" width="264" alt="everything-is-fine: five server boxes in a ring joined by message links. The top one wears a crown as leader and one box has crashed and is crossed out in red."></a></td>
<td><a href="https://github.com/not0aag/everything-is-fine"><b>everything-is-fine</b></a> &nbsp; <a href="https://not0aag.github.io/try/everything-is-fine">try it in your browser</a><br>
Runs a Raft cluster on a fake clock with bugs planted in it, 10,000 runs in 3.9 s, and replays any failure from its seed.<br>
Rust, with rayon to spread the runs across cores and serde for its JSON reports.</td>
</tr>
<tr>
<td width="264"><a href="https://github.com/not0aag/missed-it"><img src="img/plate-missed-it.png" width="264" alt="missed-it: a rider waving at a bus stop under a clock that reads 10:17, while the orange bus pulls away to the right."></a></td>
<td><a href="https://github.com/not0aag/missed-it"><b>missed-it</b></a> &nbsp; <a href="https://not0aag.github.io/try/missed-it">try it in your browser</a><br>
Plans bus trips on a real GTFS timetable, then rides each plan through simulated delays to show which transfers you'd make.<br>
Rust, with the csv crate for the feed and rayon for the simulated rides.</td>
</tr>
<tr>
<td width="264"><a href="https://github.com/not0aag/caustics"><img src="img/plate-caustics.png" width="264" alt="caustics: level rays of sunlight pass through a clear slab with a wavy back face and bend together onto a wall, where they light up a small Saturn."></a></td>
<td><a href="https://github.com/not0aag/caustics"><b>caustics</b></a> &nbsp; <a href="https://not0aag.github.io/try/caustics">try it in your browser</a><br>
Shapes a clear acrylic slab so sunlight through it draws a picture you choose, then traces millions of rays to check it (SSIM 0.988).<br>
Rust, with rustdct for the surface solve, rayon and the png crate.</td>
</tr>
<tr>
<td width="264"><a href="https://github.com/not0aag/deja-view"><img src="img/plate-deja-view.png" width="264" alt="deja-view: a holiday photo of a palm and the sun, with a dashed box on part of it, joined by dotted lines to an enlarged crop of that part."></a></td>
<td><a href="https://github.com/not0aag/deja-view"><b>deja-view</b></a> &nbsp; <a href="https://not0aag.github.io/try/deja-view">try it in your browser</a><br>
Finds crops, screenshots and captioned copies in a photo folder: 85% of copy pairs, where a perceptual hash finds 20%.<br>
Rust, with the image crate for decoding and rayon.</td>
</tr>
</table>

### The other four

- [where-did-my-disk-go](https://github.com/not0aag/where-did-my-disk-go), a CLI called `whither`,
  snapshots a folder tree as content-defined chunks and shows where the bytes went between two
  snapshots. Rust, with BLAKE3 hashing and rayon.
- [VisualTaste](https://github.com/not0aag/VisualTaste) learns which images you like from swipes
  and says why it picked each one. Python and PyTorch behind a React front end, running locally.
- [BenchFinder](https://github.com/not0aag/benchfinder) puts public benches on a map, with the
  map tiles built inside PostGIS. TypeScript and Expo on top of PostgreSQL.
- I built [GOSpot](https://github.com/not0aag/GOSpot) with two classmates: an Android app with
  live parking counts for GO stations on Lakeshore West, in Kotlin with Jetpack Compose and Firebase.

<sub>Every picture on this page is drawn by code in this repo, the sunset by <a href="scripts/draw.py">scripts/draw.py</a> and the plates by <a href="scripts/plates.py">scripts/plates.py</a>, in the palette and pixel font of my site. The echo paths on the first plate are worked out the way echo-lab does it, by mirroring the busker in each wall.</sub>
