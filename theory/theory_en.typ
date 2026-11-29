#import "style.typ": setup, title, target
#show: setup.with("en")
#set text(size: if target == "png" { 12pt } else { 13pt })
#set par(justify: false)
#set math.equation(numbering: none)

#title[The Neimark oscillator][How deterministic motion can give rise to chaos]

= Motion and kicks

A mass on a spring crosses its equilibrium position $x=0$. Between kicks, a force $2 delta v$ acts in the direction of the velocity $v$. This is *negative friction*: an external source supplies energy and the oscillations grow. In dimensionless units the equation of motion is
$ dot(v) = -(1+delta^2)x + 2 delta v, quad v = dot(x), quad delta > 0. $

*When does a kick occur?* At a crossing of $x=0$, provided the velocity at that instant reaches or exceeds the threshold $a=1$. Write $v^(-)$ for velocity immediately *before* the crossing and $v^(+)$ for velocity immediately *after*. Without a kick the two velocities coincide. A kick gives $v^(+)=v^(-)-h$, where $h$ is the jump size. For example, $v^(-)=1.4$ and $h=1$ give $v^(+)=0.4$. If the mass reaches a velocity of 1 earlier, it keeps moving until it reaches the centre.

#grid(columns: (40%, 1fr), column-gutter: 1em, align: horizon,
  image("fig_phase.png", width: 100%),
  [*Reading the plots.* A blue point $y_n$ marks the velocity at a crossing of the centre, just after any kick. A red arrow is a jump in velocity at the same position $x=0$.

  On the time plot a blue point can come just before a peak or trough. At the centre the spring force vanishes while the pumping force still accelerates the mass. A smooth extremum occurs when the two forces balance.])

*Why do nearby starts separate?* Without kicks the amplitude grows by a factor $gamma>1$ per period. From one crossing to the next, velocity reverses sign and its magnitude grows by a factor $sqrt(gamma)$ before any kick. As long as both trajectories make the same kick decision, their small initial difference grows by the same factor at each crossing. When one trajectory reaches the threshold while the other stays below it, only one mass gets a kick. In regimes H and E motion stays bounded, yet a distant velocity is sensitive to the initial conditions.

#pagebreak()
= What correlation measures

Record the velocities at successive centre crossings: $y_1, y_2, dots, y_N$. To measure how velocities relate across $k$ half-periods, compare the sequence with a copy shifted by $k$ steps. Subtract the sample mean $overline(y)$ from each velocity, multiply the deviations in each pair and average:
$ R(k) = 1/(N-k) sum_(n=1)^(N-k) (y_n-overline(y))(y_(n+k)-overline(y)). $

The plot shows $R(k)/R(0)$. At zero lag it equals one. A pair on the same side of the mean makes a positive contribution. A pair on opposite sides makes a negative one. At large lags in regimes H and E the contributions tend to cancel. The mass keeps oscillating even as correlations between distant samples decay.

*Ordinary damping for comparison.* With viscous friction it is the amplitude of the oscillation that decays. Measure two consecutive positive peak heights one full period $T$ apart.

#grid(columns: (47%, 1fr), column-gutter: 1em, align: horizon,
  image("fig_decay.png", width: 100%),
  [The *logarithmic decrement* $Lambda=ln(A_n/A_(n+1))$ measures decay per period. For weak damping the *quality factor* is $Q approx pi/Lambda$. Smaller energy losses per cycle give a higher $Q$.])

*The predator–prey analogy.* Near coexistence, choose the deviation of predator abundance from equilibrium as displacement. Its velocity is then proportional to the deviation of prey abundance. While prey remain above their equilibrium level, predators continue to increase, so their population peaks later. The classical population model produces cycles. The threshold kick belongs to the Neimark experiment.

#v(0.55em)
#text(size: 9.5pt)[Vyacheslav Pupyshev and Aleksandr Grigoryev. We thank Olga A. Chichigina, the project lead, for discussing the model, and the course lecturer Kirill S. Grigoriev for the opportunity to demonstrate it in class.

Source: R. L. Stratonovich, A. A. Ruzmaikina and O. A. Chichigina. _Dynamic chaos in an oscillator with negative friction. Anomalous mode_, 1993.]
