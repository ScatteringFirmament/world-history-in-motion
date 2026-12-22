import fs from 'fs'; import {MeshoptDecoder} from '../npm/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js';
await MeshoptDecoder.ready;
const mul=(a,b)=>{const o=new Array(16).fill(0);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o};
const trs=n=>{if(n.matrix)return n.matrix;const[t0,t1,t2]=n.translation||[0,0,0],[x,y,z,w]=n.rotation||[0,0,0,1],[a,b,c]=n.scale||[1,1,1];
return[(1-2*(y*y+z*z))*a,2*(x*y+z*w)*a,2*(x*z-y*w)*a,0,2*(x*y-z*w)*b,(1-2*(x*x+z*z))*b,2*(y*z+x*w)*b,0,2*(x*z+y*w)*c,2*(y*z-x*w)*c,(1-2*(x*x+y*y))*c,0,t0,t1,t2,1]};
for(const f of process.argv.slice(2)){
 const b=fs.readFileSync(f),L=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+L)),bin=b.subarray(20+L+8);
 const V=j.bufferViews.map(v=>{const e=v.extensions?.EXT_meshopt_compression;if(!e){const o=v.byteOffset||0;return{d:new Uint8Array(bin.subarray(o,o+v.byteLength)),s:v.byteStride}}
  const d=new Uint8Array(e.count*e.byteStride);MeshoptDecoder.decodeGltfBuffer(d,e.count,e.byteStride,new Uint8Array(bin.subarray(e.byteOffset||0,(e.byteOffset||0)+e.byteLength)),e.mode,e.filter);return{d,s:e.byteStride}});
 const T={5120:[Int8Array,1,127],5121:[Uint8Array,1,255],5122:[Int16Array,2,32767],5123:[Uint16Array,2,65535],5125:[Uint32Array,4,1],5126:[Float32Array,4,1]},N={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
 const acc=i=>{const a=j.accessors[i],v=V[a.bufferView],[C,s,m]=T[a.componentType],n=N[a.type],st=v.s||n*s,o=a.byteOffset||0,dv=new DataView(v.d.buffer,v.d.byteOffset),r=new Float64Array(a.count*n);
  const g={5120:'getInt8',5121:'getUint8',5122:'getInt16',5123:'getUint16',5125:'getUint32',5126:'getFloat32'}[a.componentType];
  for(let k=0;k<a.count;k++)for(let q=0;q<n;q++){let x=dv[g](o+k*st+q*s,true);if(a.normalized)x=Math.max(x/m,-1);r[k*n+q]=x}return r};
 const out=[],nm=[];
 const go=(i,M,p)=>{const n=j.nodes[i];M=mul(M,trs(n));p=p+'/'+(n.name||'');if(n.mesh!=null)for(const pr of j.meshes[n.mesh].primitives){if(pr.mode!=null&&pr.mode!==4)continue;const P=acc(pr.attributes.POSITION),I=pr.indices!=null?acc(pr.indices):Array.from({length:P.length/3},(_,k)=>k);const mt=j.materials?.[pr.material],id=nm.length;nm.push(p+'|'+(mt?.name||'')+'|'+(mt?.alphaMode||'')+'|'+(j.meshes[n.mesh].name||''));
   for(const q of I){const x=P[q*3],y=P[q*3+1],z=P[q*3+2];out.push(M[0]*x+M[4]*y+M[8]*z+M[12],M[1]*x+M[5]*y+M[9]*z+M[13],M[2]*x+M[6]*y+M[10]*z+M[14],id)}}
  for(const c of n.children||[])go(c,M,p)};
 for(const r of j.scenes[j.scene||0].nodes)go(r,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],'');
 fs.writeFileSync(f.replace('.glb','.f32'),Buffer.from(new Float32Array(out).buffer));fs.writeFileSync(f.replace('.glb','.names.json'),JSON.stringify(nm));console.log(f.split('/').pop(),out.length/12|0,'tris',nm.length)}
