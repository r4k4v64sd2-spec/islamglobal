// Spherical initial bearing, clockwise from geographic true north.
export const KAABA=Object.freeze({latitude:21.4225,longitude:39.8262});
const R=6371008.8,rad=Math.PI/180;
const failure=reason=>({ok:false,reason});
export function qiblaBearing(latitude,longitude,accuracy=0){
  if(![latitude,longitude,accuracy].every(Number.isFinite)||Math.abs(latitude)>90||Math.abs(longitude)>180||accuracy<0)return failure('invalid');
  // A conservative review policy, not a religious or metrological tolerance.
  const buffer=Math.max(1000,accuracy*10);
  if((90-Math.abs(latitude))*rad*R<=buffer)return failure('pole');
  const p=latitude*rad,t=KAABA.latitude*rad,d=(KAABA.longitude-longitude)*rad;
  const y=Math.sin(d)*Math.cos(t),x=Math.cos(p)*Math.sin(t)-Math.sin(p)*Math.cos(t)*Math.cos(d);
  const dot=Math.sin(p)*Math.sin(t)+Math.cos(p)*Math.cos(t)*Math.cos(d);
  const angle=Math.atan2(Math.hypot(x,y),dot);
  if(angle*R<=buffer)return failure('near_kaaba');
  if((Math.PI-angle)*R<=buffer)return failure('near_antipode');
  if(accuracy>1000)return failure('low_accuracy');
  const degrees=(Math.atan2(y,x)/rad+360)%360;
  return {ok:true,degrees,reference:'true_north',model:'sphere',accuracyMeters:accuracy};
}
