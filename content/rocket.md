## Background: why it matters

To stay in orbit just above the atmosphere you need to move sideways at about 7.8 km/s. Getting there, after fighting gravity and air on the way up, takes a total change in speed of about 9.4 km/s. That number is the **delta v budget**, and it decides almost everything about how rockets are built.

In 1903 the Russian schoolteacher Konstantin Tsiolkovsky worked out how much speed a rocket gains from burning its fuel. His answer, the **rocket equation**, shows why launch rockets are mostly fuel. For the biggest launchers it's around 85–90% of the mass at lift-off. It also shows why rockets are built in **stages**: once a fuel tank is empty, it's dead weight, so you throw it away.

The same equation governs every trip in space: going from Earth orbit to the Moon, landing on Mars, or sending a probe to Jupiter.

## The physics

**Thrust.** The engine throws exhaust out of the back at speed $u$, at a rate of $\dot m$ kilograms per second. By Newton's third law, the rocket is pushed forwards with a force

$$F = \dot m\,u$$

**Getting lighter.** If the rocket has mass $m$ and burns a small amount of fuel $\mathrm{d}m$, conservation of momentum gives a small change in speed $\mathrm{d}v = u\,\mathrm{d}m/m$. The same burn gives more speed when the rocket is lighter. Adding up all the small burns (the second tab) gives the rocket equation:

$$\Delta v = u \ln\!\left(\frac{m_0}{m_f}\right)$$

where $m_0$ is the mass full and $m_f$ is the mass empty. The logarithm is what makes rocketry so hard. To double $\Delta v$, you have to *square* the mass ratio.

**Losses.** The rocket equation is the best case. While the engines burn, gravity pulls back by $g$ every second, so a slow burn wastes speed: the **gravity loss** is about $g\,t_{\rm burn}$. Air pushes back too, by $F_{\rm drag}/m$ each second: that's the **drag loss**. So

$$v_{\rm burnout} = \Delta v_{\rm ideal} - \text{gravity loss} - \text{drag loss}$$

The bar chart on the first tab shows this sum for your rocket.

**Simplification.** Here the rocket flies straight up. Real rockets tip over soon after launch to build up the sideways speed they need for orbit.

## Things to try

- Double the burn rate. The rocket gains more speed even though the fuel is the same. Look at the gravity loss.
- Halve the burn rate until the thrust-to-weight ratio drops below 1. What happens at lift-off?
- Switch drag off. Is the drag loss bigger or smaller than you expected?
- Add a second stage. Then move the same total amount of fuel into one bigger stage and compare.
- Launch the same rocket from the Moon.
- Choose **Other body…** and launch from a "super-Earth" with twice the Earth's radius and eight times its mass. Can the rocket still get off the ground?
- On the **How much fuel?** tab, compare kerosene with hydrogen. How much of the rocket must be fuel to reach orbit?
