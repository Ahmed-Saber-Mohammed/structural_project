// Runs the project's own Python code (strucomp/) in the visitor's browser with Pyodide.
import {loadPyodide} from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

async function start(){
  const [py,files]=await Promise.all([loadPyodide(),fetch("python.json").then(r=>r.json())]);
  await py.loadPackage("numpy");
  for(const [path,text] of Object.entries(files)){
    py.FS.mkdirTree(path.slice(0,path.lastIndexOf("/")));
    py.FS.writeFile(path,text);
  }
  py.FS.mkdirTree("/app/data");
  py.runPython("import sys; sys.path.insert(0, '/app')\nimport json\nfrom strucomp.view import run");
  return py;
}
let ready=null;
const python=()=>ready??=start().catch(()=>{ready=null;throw new Error("Could not load Python in this browser. Check your connection and try again.")});

async function get(url,what,type){
  let r;
  try{r=await fetch(url)}catch{throw new Error(`Could not reach ${what}. Try again in a moment.`)}
  if(r.status===404||r.status===400)throw new Error(`${what} has no entry for that ID.`);
  if(!r.ok)throw new Error(`${what} answered with an error (HTTP ${r.status}). Try again in a moment.`);
  return r[type]();
}

async function compare({uniprot,pdb,chain},say){
  if(!/^[A-Z0-9]{6,10}$/.test(uniprot))throw new Error(`'${uniprot}' is not a UniProt accession`);
  if(!/^[0-9][A-Z0-9]{3}$/.test(pdb))throw new Error(`'${pdb}' is not a PDB ID`);
  say("Downloading the structures and starting Python in your browser. The first time takes a few seconds…");
  const model=async()=>{
    const entries=await get(`https://alphafold.ebi.ac.uk/api/prediction/${uniprot}`,"AlphaFold DB","json");
    const meta=entries.find(e=>e.uniprotAccession===uniprot)??entries[0];
    return [entries,await get(meta.cifUrl,"AlphaFold DB","text")];
  };
  const [[entries,cif],exp,py]=await Promise.all([model(),
    get(`https://files.rcsb.org/download/${pdb}.cif`,"The PDB","text"),python()]);
  say("Comparing…");
  py.FS.writeFile(`/app/data/AF-${uniprot}-meta.json`,JSON.stringify(entries));
  py.FS.writeFile(`/app/data/AF-${uniprot}.cif`,cif);
  py.FS.writeFile(`/app/data/${pdb}.cif`,exp);
  const args=py.toPy([uniprot,`${pdb}:${chain}`]);
  try{
    py.globals.set("args",args);
    return py.runPython("try:\n    out = json.dumps({'ok': run(*args)})\nexcept ValueError as e:\n    out = json.dumps({'error': str(e)})\nout");
  }finally{args.destroy()}
}

let queue=Promise.resolve();
onmessage=({data})=>{queue=queue.then(async()=>{
  const {id}=data;
  try{
    const out=JSON.parse(await compare(data,say=>postMessage({id,say})));
    postMessage(out.error?{id,error:out.error}:{id,result:JSON.stringify(out.ok)});
  }catch(e){postMessage({id,error:e.message})}
})};
