#import "style.typ": setup, title, target
#show: setup.with("en")
#set text(size: if target == "png" { 12pt } else { 13pt })
#set par(justify: false)
#set math.equation(numbering: none)

#title[The Neimark oscillator][From a moving spring to velocity correlations]

= From a spring to negative friction

Let $X$ be the displacement of a mass $m$ and $k$ the spring stiffness. For small displacements the restoring force is $-k X$. Newton’s second law gives
$ m dot.double(X)=-k X, quad omega_0=sqrt(k/m). $
Here a dot denotes a derivative in physical time. The mass oscillates at the natural angular frequency $omega_0$. Released from rest at $X=A$, it returns there after $2pi/omega_0$.

*Ordinary damping.* Add viscous friction $-b dot(X)$, with $b>0$. Then
$ m dot.double(X)+ b dot(X) + k X = 0, quad beta=b/(2m). $
For $beta<omega_0$ the amplitude envelope decays as $e^(-beta t)$. Consecutive positive peaks are one full period $T=2pi/sqrt(omega_0^2-beta^2)$ apart.

#align(center, image("fig_decay.png", width: 65%))
The *logarithmic decrement* is $Lambda=ln(A_n/A_(n+1))=beta T$. Peaks of 10 and 9.0 mm give $Lambda approx 0.11$. The *quality factor* $Q=omega_0/(2beta)$ describes the losses. For weak damping $Q approx pi/Lambda$, about 30 in this example.

#pagebreak()
= Pumping between kicks and the kick rule

An external source now supplies the force $+b dot(X)$ along the velocity. This is negative friction. Between kicks the equation is $m dot.double(X)-b dot(X)+k X=0$. Define $omega=sqrt(omega_0^2-beta^2)$. Measure time in units of $1/omega$ and displacement in a chosen length unit. With $delta=beta/omega>0$ and $v=dot(x)$ the equation in dimensionless time becomes
$ dot.double(x)-2delta dot(x)+(1+delta^2)x=0. $
In a full period $2pi$ the envelope grows by $gamma=e^(2pi delta)$. Using the same definition gives $Lambda=ln(A_n/A_(n+1))=-ln gamma=-2pi delta<0$. Substituting the *signed* damping coefficient $-delta$ into the quality-factor formula gives $Q_"signed"=-sqrt(1+delta^2)/(2delta)$. The sign indicates energy input. The quality factor of a passive oscillator is positive. These expressions describe the free motion without kicks.

*Equation of motion with kicks.* The impulsive force enters on the right-hand side:
$ dot.double(x)-2delta dot(x)+(1+delta^2)x =
 -h thin theta(dot(x)-a) thin dot(x) thin delta_("D") (x). $
The Dirac delta $delta_("D") (x)$ localizes the kick at $x=0$. Write $v^(-)$ for the velocity immediately before the crossing and $v^(+)$ for the velocity immediately after it. The step function $theta$ sets the threshold $a$. If $v^(-)>=a$ at the crossing, the kick reduces the velocity by $h$, giving $v^(+)=v^(-)-h$. For $v^(-)<a$ the velocity is unchanged. With $a=1$, $v^(-)=1.4$ and $h=1$, the velocity drops to $0.40$. If the mass reaches the threshold speed before the centre, its motion remains continuous until $x=0$.

#pagebreak()
= Poincaré section and nearby starts

Each point in the phase plane gives both displacement $x$ and velocity $v$. Draw the line $x=0$: this is our *Poincaré section*. Record crossings in either direction. On this line the displacement is already known, so a single number $y_n$, the velocity immediately after any kick, describes the state. Successive readings are one half-period $pi$ apart.

#grid(columns: (39%, 1fr), column-gutter: 1em, align: horizon,
  image("fig_phase.png", width: 100%),
  [Blue points lie on the velocity axis. Red arrows are jumps. On the velocity–time plot the corresponding points mark the same crossings.

  At a crossing without a kick the spring force vanishes and pumping continues to accelerate the mass: $dot(v)=2delta v$. The point at $x=0$ therefore precedes the velocity extremum. The extremum occurs when the spring balances the pumping force, at $(1+delta^2)x=2delta v$. It is a maximum during rightward motion and a minimum during leftward motion.])

*From one crossing to the next.* Just before the next possible kick the velocity is $z=-sqrt(gamma)y_n$. If $z<a$, record $y_(n+1)=z$. If $z>=a$, record $y_(n+1)=z-h$. These two rules are the two branches of the half-period map.

For two nearby starts the velocity difference grows by $sqrt(gamma)$ per step while both trajectories use the same branch. Eventually one mass can receive a kick while the other passes freely. In regimes H and E the motion stays bounded, although a distant velocity is sensitive to small changes in the start.

#pagebreak()
= What correlation measures

Compare the series $y_1, dots, y_N$ with a copy shifted by $k$ steps. Subtract the sample mean $overline(y)$, multiply the two deviations in each pair and average over all $N-k$ pairs:
$ R(k)=1/(N-k) sum_(n=1)^(N-k) (y_n-overline(y))(y_(n+k)-overline(y)). $
The graph shows $R(k)/R(0)$. At zero lag $R(0)$ equals the variance and the first bar equals one. Deviations of opposite sign make negative contributions. At H these dominate for $k=1$ and the normalized correlation is about $-0.81$. At large lags the contributions tend to cancel. The mass keeps oscillating even as correlations between distant readings decay.

*What sustains a stationary regime?* For unit mass the pumping power between kicks is $2delta v^2$. A kick changes the energy by $Delta E=((v^(+))^2-(v^(-))^2)/2$. Stationarity requires energy input and removal to balance on average, although an individual kick can add energy. For a Brownian particle in thermal equilibrium viscous drag removes energy and the random force of the medium replenishes it on average. In the Neimark oscillator pumping is continuous and the kicks obey a deterministic threshold rule.

*Predators and prey.* Near coexistence take the deviation of predator abundance as displacement. Its time derivative is proportional to the deviation of prey abundance. While prey stay above their equilibrium level the predator population keeps increasing, so its peak comes later. In this analogy a threshold kick might represent a severe weather event or harvesting by hunters, an additional intervention in the classical Lotka–Volterra system.

#v(0.3em)
#text(size: 9.5pt)[Vyacheslav Pupyshev and Aleksandr Grigoryev. We thank the project lead Olga A. Chichigina for discussing the model and the course lecturer Kirill S. Grigoriev for the opportunity to present it.

Sources: O. A. Chichigina, course notes on fluctuation processes, sections on the Poincaré map and the Neimark oscillator. R. L. Stratonovich, A. A. Ruzmaikina and O. A. Chichigina, _Dynamic chaos in an oscillator with negative friction. Anomalous mode_, 1993.]
