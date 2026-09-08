/** Pre-freeze alias checks matching the production lowercase/trim contract.
 * Reads topic metadata JSON; does not mutate drafts or register anything.
 */
import {readFileSync} from 'node:fs';
const files=process.argv.slice(2);
if(!files.length)throw Error('Provide draft metadata JSON paths');
for(const file of files){
 const metadata=JSON.parse(readFileSync(file,'utf8'));
 for(const [topic,item] of Object.entries(metadata)){
  const names=item.aliases;
  if(!Array.isArray(names)||!names.length||names.some(n=>typeof n!=='string'||!n.length||n.trim()!==n))throw Error(`Invalid aliases ${topic}: ${file}`);
  if(new Set(names.map(n=>n.toLowerCase())).size!==names.length)throw Error(`Duplicate aliases ${topic}: ${file}`);
 }
}
console.log(`Alias metadata: ${files.length} files passed.`);
