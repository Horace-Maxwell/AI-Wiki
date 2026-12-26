import { readFileSync } from 'node:fs';
import { volumes } from '../../data/volumes';
import { visualLibrary } from '../../lib/visual-library';
import { coverSheet } from '../../lib/diagram-covers';
export async function getStaticPaths() {
  const rows = await visualLibrary('en');
  return volumes.map(({ id: volume }) => ({
    params: { volume },
    props: { paths: rows.filter((v) => v.volume === volume).map((v) => v.url) },
  }));
}
export async function GET({ props }: { props: { paths: string[] } }) {
  const pictures = props.paths.map((path) => ({
    path,
    scene: JSON.parse(readFileSync('public' + path, 'utf8')),
  }));
  return new Response(coverSheet(pictures), {
    headers: { 'Content-Type': 'image/svg+xml; charset=utf-8' },
  });
}
