#import "style.typ": setup, title, target
#show: setup.with("en")
#set document(title: "Instructions")
#set text(size: if target == "png" { 12pt } else { 13pt })
#set par(justify: false)
#title[Instructions][The Neimark oscillator • setup and controls]

= Starting the program

Extract the entire archive. Run *NeimarkCorrelation.exe* on Windows or *NeimarkCorrelation* on Linux. Choose *Demonstration* from the menu. Press *F11* for full screen. Check the labels from the back row of the room where the demonstration will take place.

#grid(columns: (1fr, 1fr), column-gutter: .8em,
  [*Demonstration*\ #image("guide-images/en-lecture.png", width: 100%)],
  [*Advanced mode*\ #image("guide-images/en-advanced.png", width: 100%)])
The left image shows the lecture view. It has larger plots and starts paused, with motion set to ×0.50. On the right, the advanced view adds manual parameters and the half-period map. Use it for questions about the dynamics.

*Readings.* Live values are hidden at the start. “Show readings” reveals the velocities before and after the crossing, the state and the counters. “Hide readings” hides them, the kick flash and supplementary highlights. *V* toggles readings on both tabs, even with the side panel closed. The experiment keeps running. The separate “Projection” button connects the plots with a dotted line.

*Controls.* Space starts or pauses. Right arrow steps once and pauses. On the Motion tab one step equals a half-period. Adjust the speed slider to change the pace. The side arrow collapses or restores the controls. To repeat from the beginning, pause and press “Reset”.

#pagebreak()
= Motion and correlation

*The kick.* On Motion choose H and a starting offset of $epsilon=10^(-2)$. While paused, press “Reset”, then press “Step π” four times. At the fourth crossing a vertical segment appears at the centre of the phase plot. “Show readings” gives both velocities: $2.1$ before the kick and $0.44$ after it.

*Divergence.* Hide readings and press “Run”. The blue circles and orange diamonds in the bottom plot give velocities from the two starts. With these settings, at step 12 one mass receives a kick and the other passes freely. “Pause” holds the current frame.

*Correlation.* Open Correlation, choose H and press “Reset”. The lower right plot shows a unit bar at $k=0$. Press “Step” once. The copy shifts by one sample, the lower left plot shows the visible pairs’ contributions, and the lower right plot shows the completed bar at $k=1$. Show readings to see the pair count and the result. Press “Step” again to add the bar at $k=2$. The button works the same way in Advanced mode. Press “Run” for continuous animation.

#align(center, image("guide-images/en-pair.png", width: 79%))
“Build all” plots the correlation for every lag. The bar at $k=1$ extends down to about $-0.81$. At large lags the bars are close to zero.
