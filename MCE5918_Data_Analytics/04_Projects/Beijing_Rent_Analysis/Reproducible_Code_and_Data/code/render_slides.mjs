import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(root,'tmp/previews/final_slides');await fs.mkdir(out,{recursive:true});
process.chdir(out);
const p=await PresentationFile.importPptx(await FileBlob.load(path.join(root,'reports/presentation/Group43_BeijingRent.pptx')));
for(let i=0;i<p.slides.items.length;i++){
 const b=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(out,`slide-${i+1}.png`),new Uint8Array(await b.arrayBuffer()));
}
console.log(`Rendered ${p.slides.items.length} final slides`);
