## Background: why it matters

Energy is the universe's accounting system: it can change form, but it never appears from nowhere or disappears. That makes it a powerful check on any calculation, and it explains some of the biggest engineering problems in spaceflight.

A spacecraft in low Earth orbit carries about **30 megajoules of kinetic energy per kilogram**. That's roughly seven times the energy in a kilogram of TNT. To come home, all of it has to go somewhere. Almost all of it goes into heating the air and the heat shield, which is why returning capsules arrive in a ball of plasma.

Going the other way, every joule of a satellite's orbital energy had to be supplied by burning fuel. The energy budget shows where that energy ended up.

## The physics

Everything here is per kilogram of the moving body, so a rocket that throws away fuel and empty stages can still be compared fairly.

**Kinetic energy:** $\;E_k = \tfrac{1}{2}v^2$

**Potential energy.** Close to the ground, $E_p = g\,h$. Far from the planet, where gravity weakens, it becomes

$$E_p = gR^2\left(\frac{1}{R} - \frac{1}{r}\right)$$

which is zero at the surface and climbs towards $gR$ (about 62 MJ/kg for Earth) far away.

**Heat from drag.** Drag does work against the motion. Every step it takes $\frac{F_{\rm drag}}{m}\,v\,\Delta t$ out of the moving body and turns it into heat in the air and the body.

**Work done by engines or sunlight** adds energy in the same way: $\frac{F}{m}\,v\,\Delta t$ per step.

So, at every moment,

$$E_k + E_p + \text{heat} = \text{starting energy} + \text{work done}$$

**Why the totals can drift.** The simulation takes small steps of length $\Delta t$ rather than following the motion perfectly, so there's a little error each step. The "energy drift" shows how far the total wanders. Make $\Delta t$ ten times bigger and the drift grows about ten times. This is a good way to check that a simulation is trustworthy.

## Things to try

- **Newton's cannon:** energy swaps back and forth between kinetic and potential as the ball goes round an elliptical orbit. The total stays flat.
- **Skydiver:** where does the potential energy go after terminal velocity is reached?
- **Football:** how much of the kick's energy ends up as heat?
- **Landing on Mars:** what fraction of the arrival energy goes into heat?
- **Rocket launch:** compare the energy supplied by the engines with what the rocket keeps.
- Push the time step slider to its largest value on each simulation. Which one suffers most, and why?
