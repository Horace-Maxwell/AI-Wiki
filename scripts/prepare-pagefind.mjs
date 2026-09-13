/** Remove only generated Pagefind output copied from the previous dev preview. */
import { lstatSync,rmSync,realpathSync } from 'node:fs';
import { resolve,join } from 'node:path';
import { fileURLToPath } from 'node:url';
export function preparePagefind(site) {
 const root=resolve(site);
 if(realpathSync(root)!==root)throw Error('Refusing a symlinked build directory');
 const output=join(root,'pagefind');
 if(lstatSync(output,{throwIfNoEntry:false})?.isSymbolicLink())throw Error('Refusing symlinked Pagefind output');
 rmSync(output,{recursive:true,force:true});
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)) {
 preparePagefind(process.argv[2]??'dist');
 console.log('Removed previous generated Pagefind output; ready for the current index.');
}
