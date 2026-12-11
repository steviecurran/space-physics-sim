## Background: why it matters

Light has no mass, but it does carry momentum. When sunlight bounces off a mirror, it gives the mirror a tiny push. At the Earth's distance from the Sun, the push on a perfect mirror is about 9 micronewtons per square metre: roughly the weight of a large grain of sand spread over a whole square metre.

That's tiny, but a solar sail never runs out of fuel. Given a big enough, light enough sail, the push adds up over weeks and months to speeds no chemical rocket can match.

Solar sails are real. Japan's **IKAROS** (2010) sailed to Venus, and The Planetary Society's **LightSail 2** (2019) raised its orbit using sunlight alone. The **Breakthrough Starshot** project has proposed going further: gram-scale sails pushed by giant lasers to a fifth of the speed of light, which would reach Alpha Centauri in about 20 years.

For comparison, **Voyager 1**, launched in 1977, is the fastest probe now leaving the Solar System, at about 17 km/s. It would take tens of thousands of years to reach the nearest star.

**Was 'Oumuamua an alien light sail?** In 2017 astronomers spotted 'Oumuamua, the first object known to have come from another star system. As it left, it was pushed away from the Sun slightly more than gravity alone could explain. Some suggested it might be an artificial light sail. Using the physics on this page, Curran (2021) showed that light sails can't reach anywhere near the speed of light. Based on 'Oumuamua's observed properties, it would have taken about half a billion years to reach us from the nearest system it could have come from, which makes an alien probe very unlikely.

**Further reading:** S. J. Curran, ["'Oumuamua as a light sail: Evidence against artificial origin"](https://doi.org/10.1051/0004-6361/202141283), *Astronomy & Astrophysics* **649**, L17 (2021).

## The physics

**Photon pressure.** Light carrying energy $E$ carries momentum $p = E/c$. Sunlight at distance $r$ delivers power per square metre

$$I = \frac{L}{4\pi r^2}$$

where $L$ is the Sun's luminosity. A perfect mirror reflects the light straight back, which doubles the change in momentum, so the force on a sail of area $A$ is

$$F = \frac{2IA}{c} = \frac{L A}{2\pi r^2 c}$$

**Push versus pull.** The Sun's gravity also falls off as $1/r^2$. So the ratio of push to pull, $a_0/g_0$, is the same at every distance. It depends only on how many grams per square metre the sail has. If the push is bigger, the sail leaves. If not, it falls towards the Sun.

**Top speed.** The push dies away quickly as the sail moves out, so it gets most of its speed in the first few months. Using energy conservation, starting from rest at distance $r_0$:

$$v^2 = 2\,(a_0 - g_0)\,r_0\left(1 - \frac{r_0}{r}\right) \quad\Rightarrow\quad v_\infty = \sqrt{2\,(a_0 - g_0)\,r_0}$$

The speed plot compares the step-by-step simulation (blue) with this exact answer (orange dots).

**Simplifications.** The sail starts at rest, always faces the Sun and reflects all the light. A real sail released from Earth would also carry the Earth's orbital speed of about 30 km/s.

## Things to try

- Make the sail heavier until the Sun's gravity wins. What is the push-to-pull ratio at that point?
- Release the sail at 0.3 AU instead of 1 AU. How much faster does it go? Why?
- Switch off the Sun's gravity. Does it make much difference for the default sail?
- How light would a 1 km² sail need to be to reach Alpha Centauri within 1000 years?
- 'Oumuamua's extra push from the Sun was about $5\times10^{-6}$ m/s² near the Earth's distance. How does that compare with the starting push of the default sail? What does that tell you about how heavy 'Oumuamua is for its size?
