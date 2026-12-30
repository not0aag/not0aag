<p>
<a href="https://github.com/not0aag/echo-lab">
<picture>
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="img/hero-phone-still.png">
  <source media="(max-width: 767px)" srcset="img/hero-phone.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="img/hero-still.png">
  <img src="img/hero.gif" width="846" alt="The name Alen George as a street plan, seen from above, with letters for buildings. Someone claps between them. Rings of high pressure in amber and low pressure in blue spread out, bounce off the letters and fade to silence.">
</picture>
</a>
</p>

I'm a software engineer at a bank in Toronto, mostly fixing things that break in tools customers use. I can't show that code, so this is what I build on my own time, mostly in Rust.

The letters of my name are buildings seen from above, and someone claps between them. [echo-lab](https://github.com/not0aag/echo-lab) works out where the sound goes.

Five of my projects [run in your browser](https://not0aag.github.io/try/). More at [alengeorge.com](https://alengeorge.com) and [LinkedIn](https://www.linkedin.com/in/alenaijugeorge).

<p>
<a href="https://not0aag.github.io/try/umbra">
<picture>
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="img/umbra-phone-still.png">
  <source media="(max-width: 767px)" srcset="img/umbra-phone.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="img/umbra-still.png">
  <img src="img/umbra.gif" width="846" alt="The Earth on 8 April 2024 as the Sun saw it. The Moon's shadow, a soft dark patch with an amber ring at its centre, comes in from the Pacific, crosses Mexico and the United States and leaves over eastern Canada, drawing its path behind it. A clock runs from 17:18 to 19:50 UT.">
</picture>
</a>
</p>

This is the Moon's shadow crossing North America on 8 April 2024, seen from the Sun. [umbra](https://github.com/not0aag/umbra) predicts eclipses from NASA's raw position data. Its paths are within 130 metres of NASA's for 2017 and 1.2 km for 2024.

<p>
<a href="https://not0aag.github.io/try/everything-is-fine">
<picture>
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="img/cluster-phone-still.png">
  <source media="(max-width: 767px)" srcset="img/cluster-phone.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="img/cluster-still.png">
  <img src="img/cluster.gif" width="846" alt="Five servers in a ring, with messages moving between them as dots. n1 wins the vote for term 2 and is cut off by a broken route. n3 restarts and forgets that it voted, votes again for n0, and at 1.6411 seconds there are two leaders in the same term, n1 and n0.">
</picture>
</a>
</p>

Raft is a way for a group of servers to agree on one leader. I planted a bug in my version, and here two servers both win the same vote. [everything-is-fine](https://github.com/not0aag/everything-is-fine) crashes servers and cuts the network to find bugs like that. This one showed up in 17 of 100,000 runs.

<p>
<a href="https://not0aag.github.io/try/caustics">
<picture>
  <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="img/caustics-phone-still.png">
  <source media="(max-width: 767px)" srcset="img/caustics-phone.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="img/caustics-still.png">
  <img src="img/caustics.gif" width="846" alt="Simulated light that has passed through a clear block, falling on a wall that moves away. A dim swollen shape sharpens into Saturn at 100 cm, then folds into bright lines by 150 cm. On wide screens a second panel shows the same thing for a light as wide as the Sun, which stays soft.">
</picture>
</a>
</p>

This is simulated light on a wall. [caustics](https://github.com/not0aag/caustics) works out the shape of a clear, almost flat block that bends light into a picture, here Saturn. In simulated sunlight a QR code still scans half a metre away. I haven't cut a real one yet.

<p>
<a href="https://not0aag.github.io/VisualTaste/">
<picture>
  <source media="(max-width: 767px)" srcset="img/visualtaste-phone.jpg">
  <img src="img/visualtaste.jpg" width="846" alt="50,000 photos as points on a map, like star clusters, placed by what they show. On wide screens a second map places them by how they look. Green dots were liked, red crosses disliked, and a white line follows one taste as it changes.">
</picture>
</a>
</p>

[VisualTaste](https://github.com/not0aag/VisualTaste) learns what you like from swipes and says why it picked each photo. Simulated users liked 50% of their first 100 photos and 65% of their last 100. It's Python, PyTorch and React.

### The rest

- [echo-lab](https://github.com/not0aag/echo-lab) traces echoes down a street, using only Go's standard library. On my test street they account for about 80% of the sound energy at the listener.
- [deja-view](https://github.com/not0aag/deja-view) finds cropped, flipped and captioned copies of a photo. On edits it hadn't seen it caught 83%, where the usual fingerprint method caught 20%.
- [missed-it](https://github.com/not0aag/missed-it) [simulates a bus trip](https://not0aag.github.io/try/missed-it) 2,000 times with late buses. I found two Chattanooga plans that both arrive at 10:44 on paper, but one misses its connection in 40% of runs and leaves you waiting 35 minutes.
- [where-did-my-disk-go](https://github.com/not0aag/where-did-my-disk-go) compares two snapshots of a disk and shows what changed. Its total for `/usr` matches `du` to the byte.
- [copy-that](https://github.com/not0aag/copy-that) decodes Morse code from noisy recordings.
- [BenchFinder](https://github.com/not0aag/benchfinder) is an unfinished app that maps public benches.
