<h2 id="intuition">A wide window can contain holes</h2>

An output can span five input positions and yet depend on only positions 0, 2 and 4. Another can reach seven inputs, yet be twenty times as sensitive to the center as to an endpoint. Span, connected inputs and actual influence are three separate questions.

[Deep Learning, Section 9.2](https://www.deeplearningbook.org/contents/convnets.html) explains how stacking local operations grows receptive fields. [Araujo, Norris and Sim's 2019 Distill article](https://distill.pub/2019/computing-receptive-fields/) works out their sizes and positions, and explicitly points out holes and boundary effects. Here we compute both geometry and actual derivatives in small linear networks, without treating a theoretical span as a measured influence map.
