/** Keep the original MDX and its review hashes intact. Link to the actual figure,
 * including before the player is hydrated or when scripts have been disabled. */
export default function remarkDiagramAnchors() {
  return (tree) => {
    let index = 0;
    function visit(node) {
      if (node.name === 'figure' && node.attributes?.some((a) => a.name === 'data-anim')) {
        const value = index ? 'diagram-' + (index + 1) : 'diagram';
        index++;
        if (!node.attributes.some((a) => a.name === 'id')) {
          node.attributes.push({ type: 'mdxJsxAttribute', name: 'id', value });
        }
      }
      node.children?.forEach(visit);
    }
    visit(tree);
  };
}
