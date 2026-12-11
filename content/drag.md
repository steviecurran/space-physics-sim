## Background: why it matters

Air resistance is why a skydiver stops speeding up after about 12 seconds, why a feather falls more slowly than a stone, and why a football never follows the neat parabola from the textbook.

It matters just as much in space travel. Rockets lose speed pushing through the lower atmosphere. A returning capsule uses drag to shed almost all of its orbital speed, turning it into heat in the heat shield. And landing on Mars is famously hard because its air is about 60 times thinner than Earth's. That's thick enough to make a capsule glow red-hot, but too thin for a parachute to slow it to a safe landing speed. NASA's Curiosity (2012) and Perseverance (2021) rovers needed a heat shield, a supersonic parachute *and* a rocket-powered "sky crane" to get down. The whole descent takes about seven minutes.

## The physics

**Drag force.** Pushing air out of the way takes a force that grows with the *square* of the speed:

$$F_{\rm drag} = \tfrac{1}{2}\,\rho\,C_D\,A\,v^2$$

- $\rho$ is the air density.
- $A$ is the area facing the airflow.
- $C_D$ is the drag coefficient, which depends on the shape: about 0.25 for a football, about 0.7 for a belly-down skydiver, and about 1.5 for a parachute.

Double the speed and the drag goes up four times.

**Terminal velocity.** A falling body speeds up until the drag balances its weight:

$$\tfrac{1}{2}\rho C_D A v_t^2 = mg \quad\Rightarrow\quad v_t = \sqrt{\frac{2mg}{\rho\,C_D\,A}}$$

For a skydiver that's about 50 m/s (180 km/h). Opening a parachute increases $C_D A$ about 75 times, which cuts the terminal velocity by a factor of about $\sqrt{75} \approx 9$.

**Air thins with height.** The density falls off exponentially:

$$\rho(h) = \rho_0\,e^{-h/H}$$

The scale height $H$ is about 8.5 km on Earth and 11 km on Mars. That's why Felix Baumgartner could break the speed of sound when he jumped from about 39 km in 2012: up there, the air was too thin to hold him back.

**In the simulation**, drag always points against the velocity. Each step, the acceleration is gravity plus drag divided by the mass. The parachute opens over a few seconds rather than instantly, as real ones do.

## Things to try

- **Skydiver:** make the skydiver heavier. Does a heavy person fall faster? By how much?
- **Skydiver:** open the parachute after only 5 seconds. Then try 90 seconds from 4000 m.
- **Skydiver:** tick "Air thins with height" and jump from 6000 m. Why is the top speed higher at first?
- **Football:** compare a ping-pong ball (2.7 g, 2 cm), a football and a shot put (4000 g, 5 cm), all kicked at the same speed.
- **Football:** without drag, 45° gives the longest range. Find the best angle with drag.
- **Mars:** make the entry angle steeper, then shallower. What happens to the peak deceleration and the landing speed?
- **Mars:** tick the Earth comparison. Why does the same capsule land so much more gently on Earth?
