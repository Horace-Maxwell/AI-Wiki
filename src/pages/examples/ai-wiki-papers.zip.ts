import { buildPaperPack } from '../../lib/paper-pack';
export async function GET() {
  const archive = await buildPaperPack();
  return new Response(new Uint8Array(archive), {
    headers: {
      'Content-Type': 'application/zip',
      'Content-Disposition': 'attachment; filename="ai-wiki-papers.zip"',
    },
  });
}
