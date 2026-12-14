const assert = require('node:assert/strict');
const {attach} = require('../shared/viewer-controls.js');
let handler;
const mv = {cameraOrbit:'overview',cameraTarget:'target',autoRotate:true,
 getCameraOrbit:()=>({theta:0,phi:1,radius:2}),getCameraTarget:()=>({x:1,y:2,z:3}),
 setAttribute(){},removeAttribute(){}};
const control = attach(mv,{host:{addEventListener:(n,h)=>handler=h,removeEventListener(){}}});
function key(k,target={}) {handler({key:k,target,preventDefault(){}})}
key('i'); assert.equal(mv.cameraTarget,'1m 2.08m 3m');
key('k'); assert.equal(mv.cameraTarget,'1m 1.92m 3m');
key('ArrowUp'); assert.equal(mv.cameraOrbit,'0rad 0.9rad 2m');
key('w'); assert.equal(mv.cameraOrbit,'0rad 1rad 1.6m');
key('r'); assert.equal(mv.cameraOrbit,'overview'); assert.equal(mv.cameraTarget,'target');
key(' '); assert.equal(mv.autoRotate,true);
key('w',{tagName:'INPUT'}); assert.equal(mv.cameraOrbit,'overview');
control.dispose();
console.log('Shared controls: pan axis, orbit, zoom, reset, rotation, input focus passed');
