## Alen George

Software engineer in Toronto. I like problems where the answer can be checked against something independent: numerical code, binary file formats, recommenders measured on simulated users.

<a href="https://github.com/not0aag/umbra"><img src="https://raw.githubusercontent.com/not0aag/umbra/main/docs/img/2024-04-08.svg" alt="Path of the 8 April 2024 total solar eclipse, computed by Umbra" width="100%"></a>

[Umbra](https://github.com/not0aag/umbra) (Rust) predicts solar eclipses from NASA JPL's binary ephemeris. It has its own SPK reader, a port of the IAU 2006/2000B precession and nutation models, and fits the Moon's shadow geometry itself. Its path of totality for 2017 matches NASA's DE405-based table to 0.13 km, and it finds all 22 eclipses of NASA's 2021–2030 catalogue with the right type. The map above is its output.

[VisualTaste](https://github.com/not0aag/VisualTaste) (Python, PyTorch, React) is an image recommender that learns from swipes and can explain each pick. Seven recommenders are compared on simulated users with planted interests, 20 paired seeds per comparison, and the neural ranker that didn't beat logistic regression is reported as a negative result.

[BenchFinder](https://github.com/not0aag/benchfinder) (TypeScript, PostGIS) maps public benches. Tiles are served straight from PostGIS, OpenStreetMap data and community edits live in separate tables so the ODbL stays clean, and edits move through trust states that only database functions can change.

[alengeorge.me](https://www.alengeorge.me)
