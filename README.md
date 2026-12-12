<h1 align="center">Hey, I'm Alen</h1>

<p align="center">
  Associate Software Engineer at TD in Toronto. Software Development grad from Sheridan College.<br>
  I like problems where the answer can be checked against something independent.
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/alenaijugeorge">LinkedIn</a> &nbsp;·&nbsp;
  <a href="https://www.alengeorge.me">alengeorge.me</a>
</p>

<br>

<table>
  <tr>
    <td valign="top" width="34%">
      <h3>What I build</h3>
      Simulators, solvers and tools that come with a way to prove they work: an eclipse path
      checked against NASA's table, a disk scan against <code>du</code>, a Raft cluster against
      bugs I planted in it.
    </td>
    <td valign="top" width="33%">
      <h3>What I use</h3>
      Rust and Go for most of my own projects. TypeScript, Python and Kotlin for apps.
      PostgreSQL and PostGIS, PyTorch, React, Expo, Firebase. CI on Linux, macOS and Windows.
    </td>
    <td valign="top" width="33%">
      <h3>Start here</h3>
      <a href="https://github.com/not0aag/umbra">Umbra</a>: solar eclipses from NASA's raw ephemeris<br>
      <a href="https://github.com/not0aag/everything-is-fine">Everything Is Fine</a>: Raft on a fake clock, broken on purpose<br>
      <a href="https://github.com/not0aag/VisualTaste">VisualTaste</a>: an image recommender that learns from swipes
    </td>
  </tr>
</table>

<p align="center">
  <img src="img/languages.svg" alt="Bar chart of the languages in my public repositories, by size of code, redrawn every week" width="100%">
</p>

## Projects

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/umbra"><img src="https://raw.githubusercontent.com/not0aag/umbra/main/docs/img/banner.png" alt="umbra: solar eclipses from NASA's raw ephemeris" width="100%"></a>
      <b><a href="https://github.com/not0aag/umbra">Umbra</a></b> · Rust<br>
      Predicts solar eclipses from NASA JPL's binary ephemeris. Its 2017 path of totality lands
      within 0.13 km of NASA's table.
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/everything-is-fine"><img src="https://raw.githubusercontent.com/not0aag/everything-is-fine/main/docs/img/banner.png" alt="everything is fine: a Raft cluster on a fake clock, broken on purpose" width="100%"></a>
      <b><a href="https://github.com/not0aag/everything-is-fine">Everything Is Fine</a></b> · Rust<br>
      A Raft cluster in a deterministic simulator. 10,000 clusters in 3.9 s, and every planted
      bug caught and replayable from one number.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/VisualTaste"><img src="img/visualtaste.png" alt="VisualTaste: an image recommender that learns your taste from swipes" width="100%"></a>
      <b><a href="https://github.com/not0aag/VisualTaste">VisualTaste</a></b> · Python, PyTorch, React<br>
      Learns your taste in images from swipes and explains each pick. Seven recommenders
      compared on simulated users.
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/caustics"><img src="https://raw.githubusercontent.com/not0aag/caustics/main/docs/images/banner.png" alt="caustics: a clear block whose surface bends sunlight into a picture" width="100%"></a>
      <b><a href="https://github.com/not0aag/caustics">Caustics</a></b> · Rust<br>
      Designs a clear acrylic slab whose surface bends sunlight into a chosen picture, using
      optimal transport, then checks it by tracing millions of rays.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/where-did-my-disk-go"><img src="https://raw.githubusercontent.com/not0aag/where-did-my-disk-go/main/docs/img/banner.png" alt="where did my disk go: du tells you how big things are, this tells you what changed" width="100%"></a>
      <b><a href="https://github.com/not0aag/where-did-my-disk-go">Where Did My Disk Go</a></b> · Rust<br>
      Snapshots a directory tree as content-defined chunks and shows which bytes are new, freed
      or moved. Scans a warm <code>/usr</code> at 3 GiB/s.
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/missed-it"><img src="https://raw.githubusercontent.com/not0aag/missed-it/main/docs/img/banner.png" alt="missed it: trip planners assume the bus is on time, this one rides your plan 2,000 times" width="100%"></a>
      <b><a href="https://github.com/not0aag/missed-it">Missed It</a></b> · Rust<br>
      Plans bus trips on a real timetable, then rides each plan 2,000 times through simulated
      delays to see which transfers you actually make.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/deja-view"><img src="https://raw.githubusercontent.com/not0aag/deja-view/main/docs/images/banner.png" alt="deja-view: finds the crops, screenshots and edited copies of your photos that image hashes miss" width="100%"></a>
      <b><a href="https://github.com/not0aag/deja-view">Deja View</a></b> · Rust<br>
      Finds crops, screenshots and captioned copies in a photo folder by matching corners. 85%
      of copy pairs found, where a perceptual hash finds 20%.
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/not0aag/benchfinder"><img src="img/benchfinder.png" alt="BenchFinder: find a good place to sit" width="100%"></a>
      <b><a href="https://github.com/not0aag/benchfinder">BenchFinder</a></b> · TypeScript, Expo, PostGIS<br>
      Maps public benches. Tiles are built inside PostGIS, and every access rule is tested in
      both directions.
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center" valign="top">
      <a href="https://github.com/not0aag/GOSpot"><img src="img/gospot.png" alt="GOSpot: live parking for GO Transit commuters" width="50%"></a><br>
      <b><a href="https://github.com/not0aag/GOSpot">GOSpot</a></b> · Kotlin, Jetpack Compose, Firebase<br>
      Live parking counts for GO stations on the Lakeshore West line, built with two classmates.
      Geofences check you in and out.
    </td>
  </tr>
</table>
