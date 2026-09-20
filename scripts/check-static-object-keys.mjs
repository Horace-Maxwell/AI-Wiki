/** Reject duplicate literal object keys before a publication candidate is frozen. */
import ts from 'typescript';
import {readFileSync} from 'node:fs';
export function duplicates(source, file='candidate.ts') {
 const tree=ts.createSourceFile(file,source,ts.ScriptTarget.Latest,true);
 if(tree.parseDiagnostics.length)throw Error('Invalid TypeScript syntax: '+file);
 const found=[];
 function visit(node){
  if(ts.isObjectLiteralExpression(node)){
   const seen=new Set();
   for(const prop of node.properties){
    const name=prop.name;
    if(!name||!(ts.isIdentifier(name)||ts.isStringLiteral(name)||ts.isNumericLiteral(name)))continue;
    const key=name.text;
    if(seen.has(key))found.push({key,line:tree.getLineAndCharacterOfPosition(name.getStart(tree)).line+1});
    seen.add(key);
   }
  }
  ts.forEachChild(node,visit);
 }
 visit(tree);return found;
}
if(process.argv[1]?.endsWith('/check-static-object-keys.mjs')){
 const files=process.argv.slice(2);if(!files.length)throw Error('Explicit TypeScript paths required');
 for(const file of files){const found=duplicates(readFileSync(file,'utf8'),file);if(found.length)throw Error(JSON.stringify({file,duplicates:found}));}
 console.log(`Static object keys: ${files.length} files passed; computed keys and spreads excluded.`);
}
