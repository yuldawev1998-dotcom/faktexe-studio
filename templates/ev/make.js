const fs=require('fs');const topo=require('topojson-client');
function load(res){const t=JSON.parse(fs.readFileSync(`node_modules/world-atlas/countries-${res}.json`));return topo.feature(t,t.objects.countries).features;}
function mkProj(bb,rect){ // bb=[lon0,lat0,lon1,lat1]
  const latc=(bb[1]+bb[3])/2,cl=Math.cos(latc*Math.PI/180);
  const w=(bb[2]-bb[0])*cl,h=(bb[3]-bb[1]);const k=Math.min(rect[2]/w,rect[3]/h);
  const ox=rect[0]+(rect[2]-w*k)/2,oy=rect[1]+(rect[3]-h*k)/2;
  return([lon,lat])=>[+(ox+(lon-bb[0])*cl*k).toFixed(1),+(oy+(bb[3]-lat)*k).toFixed(1)];}
function rings(f,P,minD=1.6){const g=f.geometry;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;const out=[];
  for(const poly of polys){const r=poly[0];const pts=[];let last=null;for(const c of r){const p=P(c);if(!last||Math.hypot(p[0]-last[0],p[1]-last[1])>=minD){pts.push(p);last=p;}}
    if(pts.length>4){let a=0;for(let i=0;i<pts.length;i++){const j=(i+1)%pts.length;a+=pts[i][0]*pts[j][1]-pts[j][0]*pts[i][1];}if(Math.abs(a)>40)out.push(pts.flat());}}
  return out;}
function build(res,ids,bb,rect,cities,route){const F=load(res);const P=mkProj(bb,rect);const C={};
  for(const f of F){const id=+f.id;if(ids[id])C[ids[id]]=rings(f,P);}
  const cit={};for(const[k,v]of Object.entries(cities))cit[k]=P([v[1],v[0]]);
  // route: densify great-circle-ish linear in lon/lat
  const R=[];for(let i=0;i<route.length-1;i++){const a=route[i],b=route[i+1];const n=24;for(let j=0;j<n;j++){const u=j/n;R.push(P([a[1]+(b[1]-a[1])*u,a[0]+(b[0]-a[0])*u]));}}R.push(P([route.at(-1)[1],route.at(-1)[0]]));
  return{C,cit,R:R.flat()};}
// Central Asia
const UZ=build('50m',{860:'UZ',398:'KZ',795:'TM',417:'KG',762:'TJ',4:'AF',364:'IR'},[55.5,37.0,73.5,46.0],[60,540,960,860],
 {TOSHKENT:[41.31,69.28],NUKUS:[42.46,59.61],SAMARQAND:[39.65,66.96],BUXORO:[39.77,64.42]},
 [[41.31,69.28],[40.48,68.78],[40.12,67.84],[39.65,66.96],[39.77,64.42],[40.4,62.9],[41.38,60.36],[42.46,59.61]]);
// Europe
const EU=build('10m',{276:'DE',208:'DK',752:'SE',528:'NL',56:'BE',250:'FR',756:'CH',40:'AT',203:'CZ',616:'PL',578:'NO',442:'LU'},[5.6,47.2,16.2,58.2],[90,470,900,1000],
 {SHTUTGART:[48.78,9.18],MALMYO:[55.60,13.00],HAMBURG:[53.55,10.0],KOPENGAGEN:[55.68,12.57]},
 [[48.78,9.18],[49.45,8.9],[50.11,8.68],[51.3,9.4],[52.37,9.73],[53.55,10.0],[54.32,10.13],[54.78,9.43],[55.49,9.47],[55.40,10.39],[55.33,11.15],[55.68,12.57],[55.60,13.00]]);
fs.writeFileSync('../final/mapdata.js','const MAP_UZ='+JSON.stringify(UZ)+';\nconst MAP_EU='+JSON.stringify(EU)+';\n');
console.log(Object.fromEntries(Object.entries(UZ.C).map(([k,v])=>[k,v.length])),UZ.cit,Object.fromEntries(Object.entries(EU.C).map(([k,v])=>[k,v.length])),EU.cit);
// route length km
function hav(a,b){const R=6371,r=Math.PI/180;const dl=(b[0]-a[0])*r,dg=(b[1]-a[1])*r;const h=Math.sin(dl/2)**2+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin(dg/2)**2;return 2*R*Math.asin(Math.sqrt(h));}
