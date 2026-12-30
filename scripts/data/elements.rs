//! Besselian elements of the 8 April 2024 eclipse every minute, and Toronto's times, as CSV on stdout.
use umbra::{besselian::FitOptions, ephemeris::Ephemeris, geo::Observer, local::circumstances, search::eclipse_near, spk::Spk, time::{DeltaT, Ut}};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let eph = Ephemeris::new(Spk::open(std::env::args().nth(1).ok_or("usage: elements <de.bsp>")?)?)?;
    let found = eclipse_near(&eph, Ut::parse("2024-04-08")?, DeltaT::Model, FitOptions::default())?;
    let b = &found.besselian;
    let c = circumstances(b, &Observer::new(43.64, -79.39, 0.0)?)?.ok_or("no eclipse")?;
    eprintln!("Toronto {} / {} / {}", c.c1.ok_or("c1")?.ut, c.max.ut, c.c4.ok_or("c4")?.ut);
    println!("hour,x,y,d,mu,l1,l2,tan_f1,tan_f2");
    let zero = b.hours_from_ut(Ut::parse("2024-04-08")?);
    for k in 16 * 60..=22 * 60 {
        let h = f64::from(k) / 60.0;
        let e = b.at(zero + h);
        println!("{h:.6},{:.9},{:.9},{:.9},{:.9},{:.9},{:.9},{:.9},{:.9}", e.x, e.y, e.d, e.mu, e.l1, e.l2, e.tan_f1, e.tan_f2);
    }
    Ok(())
}
