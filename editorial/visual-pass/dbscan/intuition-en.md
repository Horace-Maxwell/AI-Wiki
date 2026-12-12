<h2 id="intuition">Two crowds and one person between them</h2>

Picture two crowds standing a few steps apart, with one person in the middle close enough to greet someone on either side. Should that one person merge the two crowds into one? A rule that links every nearby pair says yes. DBSCAN asks an extra question: is there enough company around each point to let a connection continue through it?

That distinction helps when groups bend around empty space, or when some records belong to no group at the chosen scale. Unlike [k-means](/en/wiki/kmeans/), DBSCAN does not start by fixing a number of centers. It starts with a distance scale and a required local count. The count and scale express a modeling decision; they do not discover what the word “group” means for your application.

Ester, Kriegel, Sander and Xu introduced DBSCAN in their 1996 KDD paper on spatial databases. Its construction separates core points, border points, and noise, and allows expansion only from core points. [Original paper, §§3–4](https://file.biolab.si/papers/1996-DBSCAN-KDD.pdf)

Next we build a ten-record example where the middle record touches both crowds yet cannot merge them, then change one parameter and watch that conclusion reverse.
