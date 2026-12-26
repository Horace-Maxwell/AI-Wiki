import type { Display } from '../../lib/experiment-inspect';
import Attention from './Attention';
import { Projection, Bayes, Descent, Fit } from './Foundations';
import { Search, Minimax, Resolve, Domains } from './Reasoning';
import { Vote, Clusters, Tree, Margin } from './Classifiers';
import { Backward, Conv, Recur } from './Neural';
import { Pairs, Sample, Diffuse, Directions } from './Language';
import { Arms, Q, Adjust, Results } from './Decisions';
export default function Experiment(props: Display) {
  switch (props.id) {
    case 'attention':
      return <Attention {...props} />;
    case 'projection':
      return <Projection {...props} />;
    case 'bayes':
      return <Bayes {...props} />;
    case 'gradient-descent':
      return <Descent {...props} />;
    case 'overfitting':
      return <Fit {...props} />;
    case 'search':
      return <Search {...props} />;
    case 'minimax':
      return <Minimax {...props} />;
    case 'resolution':
      return <Resolve {...props} />;
    case 'constraints':
      return <Domains {...props} />;
    case 'knn':
      return <Vote {...props} />;
    case 'kmeans':
      return <Clusters {...props} />;
    case 'decision-tree':
      return <Tree {...props} />;
    case 'svm':
      return <Margin {...props} />;
    case 'backprop':
      return <Backward {...props} />;
    case 'convolution':
      return <Conv {...props} />;
    case 'rnn':
      return <Recur {...props} />;
    case 'bpe':
      return <Pairs {...props} />;
    case 'sampling':
      return <Sample {...props} />;
    case 'diffusion':
      return <Diffuse {...props} />;
    case 'embeddings':
      return <Directions {...props} />;
    case 'bandits':
      return <Arms {...props} />;
    case 'qlearning':
      return <Q {...props} />;
    case 'causal':
      return <Adjust {...props} />;
    case 'retrieval':
      return <Results {...props} />;
    default:
      throw new Error('Unknown experiment ' + props.id);
  }
}
