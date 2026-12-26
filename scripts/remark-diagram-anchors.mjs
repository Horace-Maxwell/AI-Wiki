/**
 * Lift the first scene into the article header at compile time. Its caption stays
 * with the worked example as a link back. Authoring, anchors, saved SVG and
 * translation hashes all have one source. A failed fetch never hides the figure.
 */
export default function remarkDiagramAnchors() {
  return (tree, file) => {
    let index = 0;
    let loadedChart = false;
    const data = file?.data?.astro?.frontmatter;
    const attr = (node, name) => node.attributes?.find((a) => a.name === name)?.value;
    function visit(node) {
      if (node.name === 'img' && !loadedChart && !String(attr(node, 'src')).startsWith('/anim/')) {
        loadedChart = true;
        const loading = node.attributes?.find((a) => a.name === 'loading');
        if (loading?.value === 'lazy') loading.value = 'eager';
      }
      if (node.name === 'figure' && attr(node, 'data-anim')) {
        const value = index ? 'diagram-' + (index + 1) : 'diagram';
        index++;
        const img = node.children?.find((n) => n.name === 'img');
        const caption = node.children?.find((n) => n.name === 'figcaption');
        if (
          index === 1 &&
          data &&
          img &&
          caption &&
          data.topic &&
          attr(node, 'data-lang') === data.locale
        ) {
          const zh = data.locale === 'zh';
          data.primaryDiagram = {
            src: attr(img, 'src'),
            alt: attr(img, 'alt'),
            path: attr(node, 'data-anim'),
            width: attr(img, 'width'),
            height: attr(img, 'height'),
          };
          node.name = 'aside';
          node.attributes = [
            { type: 'mdxJsxAttribute', name: 'className', value: 'article-diagram-recap' },
          ];
          caption.name = 'div';
          node.children = [
            {
              type: 'paragraph',
              children: [
                {
                  type: 'link',
                  url: '#diagram',
                  children: [{ type: 'text', value: zh ? '回看图解 ↑' : 'Revisit the diagram ↑' }],
                },
              ],
            },
            caption,
          ];
          return;
        }
        if (!attr(node, 'id')) node.attributes.push({ type: 'mdxJsxAttribute', name: 'id', value });
      }
      node.children?.forEach(visit);
    }
    visit(tree);
  };
}
