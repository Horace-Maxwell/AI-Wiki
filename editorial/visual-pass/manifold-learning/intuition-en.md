<h2 id="intuition">The gap across a bend is not the route around it</h2>

Stand at one end of a U-shaped walkway. The other end is two units away across the open gap, but walking around the bend takes six units. Both distances are reasonable; they answer different questions about which movements are allowed.

Manifold learning tries to find lower-dimensional coordinates that keep a chosen kind of structure in the observations. A photograph may hold thousands of pixel values while changing mostly with a few factors such as viewpoint. The count of recorded coordinates is the ambient dimension, and the count of local degrees of freedom is the intrinsic dimension. A low intrinsic dimension is an assumption to investigate, not a property guaranteed by having a large dataset.

Our example places seven points along a bent path in a two-dimensional plane. We build a neighborhood graph, measure routes through it, and recover coordinates from those distances. Changing one radius turns the long route into a shortcut. The picture is small enough that you can spot the offending edges yourself.

Tenenbaum, de Silva and Langford's Isomap paper combines neighborhood construction, shortest paths and classical multidimensional scaling (MDS). Its goal is to represent intrinsic geometry estimated from local connections. [Original paper, Table 1](https://pca.narod.ru/ISOMAPGlobalGeometric.pdf)
