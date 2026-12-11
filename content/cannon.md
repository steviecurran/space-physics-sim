## Background: why it matters

Isaac Newton imagined a cannon on top of a mountain so tall that it pokes out of the air. Fire the ball gently and it falls to the ground nearby. Fire it harder and it lands further away. Fire it hard enough and the Earth curves away beneath the ball as fast as the ball falls towards it, so it never lands. It is in **orbit**. His sketch of the idea appeared in *A Treatise of the System of the World*, published in 1728.

This thought experiment is the key to all of spaceflight. The International Space Station isn't floating because there's no gravity up there. At 400 km, gravity is still about 90% as strong as on the ground. The ISS is falling all the time, but it's moving sideways at about 7.7 km/s, so it keeps missing the Earth. It goes round once every 92 minutes or so.

The same physics explains satellites, the Moon going round the Earth, the planets going round the Sun, and why it takes so much energy to leave the Earth altogether.

## The physics

**Gravity gets weaker further out.** It falls off with the square of the distance from the centre of the planet:

$$g(r) = g\,\frac{R^2}{r^2}$$

where $g$ is the gravity at the surface and $R$ is the planet's radius.

**Circular orbit.** For the ball to move in a circle of radius $r$, gravity has to supply exactly the centripetal acceleration $v^2/r$:

$$\frac{v^2}{r} = \frac{gR^2}{r^2} \quad\Rightarrow\quad v_{\rm circ} = \sqrt{\frac{gR^2}{r}}$$

Near the Earth's surface that's about 7.9 km/s. On the Moon it's only about 1.7 km/s.

**Escape.** The ball escapes if its kinetic energy is enough to climb all the way out of the planet's gravity:

$$\tfrac{1}{2}v^2 \ge \frac{gR^2}{r} \quad\Rightarrow\quad v_{\rm esc} = \sqrt{2}\,v_{\rm circ}$$

**In between.** Faster than circular but slower than escape gives an ellipse. The further out the orbit, the longer it takes: the period grows as $T \propto r^{3/2}$ (Kepler's third law).

**How the simulation works.** Every second it works out the pull of gravity towards the centre, changes the velocity by $a\,\Delta t$, then moves the ball by $v\,\Delta t$. It never "knows" about orbits or ellipses. They come out of the small steps on their own.

## Things to try

- Find the speed where the ball *just* goes round without landing. Compare it with the circular speed shown under the sliders.
- Set the speed a little above circular. The orbit becomes an ellipse: watch the height and speed panels swap over, fastest when lowest.
- Switch to the Moon and fire at 2 km/s. Why is it so much easier to orbit the Moon?
- Fire at 60° above the horizontal. Can you still get into orbit? What happens to the lowest point of the orbit?
- Try speeds just below and just above the escape speed in the **Several speeds** tab.
- Choose **Other body…** and enter Jupiter (mass $1.90\times10^{27}$ kg, radius 69,911 km). How fast must the cannon fire to orbit it?
- Now try the dwarf planet Ceres ($9.4\times10^{20}$ kg, 470 km), then a small asteroid ($10^{15}$ kg, 5 km). Could you throw a ball into orbit around the asteroid by hand?
