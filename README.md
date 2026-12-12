## Hey, I'm Alen

I'm a developer in Toronto, and Rust is what I like working in most. I go after problems where the
answer can be checked against something independent: an eclipse path against NASA's table, a disk
scan against `du`, a distributed system against the bug I planted in it. Not everything is Rust,
though. There's a PyTorch image recommender, a TypeScript map app and a Kotlin Android app in here
too. The Rust projects are tested in CI on Linux, macOS and Windows.

<a href="https://github.com/not0aag/umbra"><img src="https://raw.githubusercontent.com/not0aag/umbra/main/docs/img/banner.png" alt="umbra: solar eclipses from NASA's raw ephemeris, with paths that match NASA's own" width="100%"></a>

[Umbra](https://github.com/not0aag/umbra) (Rust) reads NASA JPL's binary ephemeris files with its
own parser and predicts solar eclipses from them. Its path of totality for 2017 lands within
0.13 km of NASA's table, it gives all 22 eclipses of 2021 to 2030 the right type, and it finds the
32 eclipses of 2017 to 2030 in 75 ms.

<a href="https://github.com/not0aag/VisualTaste"><img src="img/visualtaste.png" alt="VisualTaste: an image recommender that learns your taste from swipes, shown with a simulated user's first swipes and the same user's swipes after 1,000" width="100%"></a>

[VisualTaste](https://github.com/not0aag/VisualTaste) (Python, PyTorch, React) is an image
recommender that learns from swipes and can explain each pick. Seven recommenders are compared on
simulated users with planted interests, 20 paired seeds per comparison, and the neural ranker that
didn't beat logistic regression is reported as a negative result.

<a href="https://github.com/not0aag/benchfinder"><img src="img/benchfinder.png" alt="BenchFinder: find a good place to sit" width="100%"></a>

[BenchFinder](https://github.com/not0aag/benchfinder) (TypeScript, Expo, PostGIS) maps public
benches. Map tiles are built inside PostGIS and served by an edge function, so the phone never
downloads benches as rows. A bench's verification state can only change inside Postgres functions
that check a table of allowed moves, and every access rule has a test for both its allow and deny
case.

<a href="https://github.com/not0aag/GOSpot"><img src="img/gospot.png" alt="GOSpot: live parking for GO Transit commuters, counted by the people who park there" width="100%"></a>

[GOSpot](https://github.com/not0aag/GOSpot) (Kotlin, Jetpack Compose, Firebase) shows how full each
GO station's parking lot is on the Lakeshore West line. Every check-in updates a shared count in a
Firestore transaction, and geofences around the stations can check you in and out on their own. I
built it with two classmates for our Advanced Android course.

<a href="https://github.com/not0aag/everything-is-fine"><img src="https://raw.githubusercontent.com/not0aag/everything-is-fine/main/docs/img/banner.png" alt="everything is fine: a Raft cluster on a fake clock, broken on purpose, with every failure replayable from one number" width="100%"></a>

[Everything Is Fine](https://github.com/not0aag/everything-is-fine) (Rust) runs a Raft cluster
inside a deterministic simulator, with a fake clock, a fake network and faults drawn from one seed.
It gets through 10,000 simulated clusters in 3.9 seconds, catches all four bugs planted in the
protocol, and shrinks a failing run from 136 faults to the 6 that matter.

<a href="https://github.com/not0aag/where-did-my-disk-go"><img src="https://raw.githubusercontent.com/not0aag/where-did-my-disk-go/main/docs/img/banner.png" alt="where did my disk go: du tells you how big things are, this tells you what changed" width="100%"></a>

[Where Did My Disk Go](https://github.com/not0aag/where-did-my-disk-go) (Rust) snapshots a
directory tree as content-defined chunks and tells you, between two snapshots, which bytes are new,
freed, kept or moved. It scans a warm `/usr` at 3 GiB/s and agrees with `du` to the byte.

<a href="https://github.com/not0aag/missed-it"><img src="https://raw.githubusercontent.com/not0aag/missed-it/main/docs/img/banner.png" alt="missed it: trip planners assume the bus is on time, this one rides your plan 2,000 times" width="100%"></a>

[Missed It](https://github.com/not0aag/missed-it) (Rust) plans bus trips on Chattanooga's
published timetable with the Connection Scan Algorithm, then rides each plan 2,000 times through
simulated delays. Of two plans that both arrive at 10:44 on paper, one makes its change in 60% of
runs and the other in all but one.

<a href="https://github.com/not0aag/caustics"><img src="https://raw.githubusercontent.com/not0aag/caustics/main/docs/images/banner.png" alt="caustics: a clear block whose surface bends sunlight into a picture" width="100%"></a>

[Caustics](https://github.com/not0aag/caustics) (Rust) uses optimal transport to design a slab of
clear acrylic whose surface bends sunlight into a chosen picture on the wall, then checks the
design by tracing millions of rays from a Sun half a degree wide.

<a href="https://github.com/not0aag/deja-view"><img src="https://raw.githubusercontent.com/not0aag/deja-view/main/docs/images/banner.png" alt="deja-view: finds the crops, screenshots and edited copies of your photos that image hashes miss" width="100%"></a>

[Deja View](https://github.com/not0aag/deja-view) (Rust) finds the crops, screenshots, rotations
and captioned copies in a photo folder by matching corners, the way panorama stitchers do, and
says how each pair is related. It finds 85% of the copy pairs in its test set, where a perceptual
hash finds 20%.

[alengeorge.me](https://www.alengeorge.me)
