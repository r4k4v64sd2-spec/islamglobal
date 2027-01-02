// REVIEW ONLY. Approximate solar coordinates: https://aa.usno.navy.mil/faq/sun_approx
// Angle conventions: https://praytimes.org/docs/methods ; not official local timetables.
const rad=Math.PI/180, MIN=60000, DAY=86400000;
const wrap=(x,n)=>((x%n)+n)%n;
export const METHODS=Object.freeze({MWL:Object.freeze([18,17]),ISNA:Object.freeze([15,15]),Egypt:Object.freeze([19.5,17.5]),Karachi:Object.freeze([18,18])});
function sun(ms){
 const d=ms/DAY+2440587.5-2451545;
 const g=wrap(357.529+.98560028*d,360)*rad,q=wrap(280.459+.98564736*d,360),l=(q+1.915*Math.sin(g)+.020*Math.sin(2*g))*rad,e=(23.439-.00000036*d)*rad;
 const ra=Math.atan2(Math.cos(e)*Math.sin(l),Math.cos(l))/rad;
 return {decl:Math.asin(Math.sin(e)*Math.sin(l)),eq:4*(wrap(q-ra+180,360)-180)};
}
function format(ms,formatter){const p=Object.fromEntries(formatter.formatToParts(new Date(ms)).map(x=>[x.type,x.value]));return {date:p.year+'-'+p.month+'-'+p.day,time:p.hour+':'+p.minute,offset:p.timeZoneName};}
const no=reason=>({ok:false,reason});
export function prayerTimes({date,latitude,longitude,timeZone,method,asrFactor,highLatitude='none'}={}){
 if(typeof date!=='string'||!/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(date)||![latitude,longitude].every(Number.isFinite)||Math.abs(latitude)>=90||Math.abs(longitude)>180||!Object.hasOwn(METHODS,method)||![1,2].includes(asrFactor)||typeof timeZone!=='string'||!['none'].includes(highLatitude))return no('invalid_input_or_unsupported_policy');
 // Only named IANA zones (or UTC), no manually supplied fixed-offset strings.
 if(timeZone!=='UTC'&&!/^[A-Za-z][A-Za-z0-9_+.-]*(\/[A-Za-z0-9_+.-]+)+$/.test(timeZone))return no('invalid_timezone');
 const base=Date.parse(date+'T00:00:00Z');if(!Number.isFinite(base)||new Date(base).toISOString().slice(0,10)!==date)return no('invalid_date');
 let formatter;try{formatter=new Intl.DateTimeFormat('en-CA',{timeZone,calendar:'gregory',numberingSystem:'latn',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZoneName:'longOffset'});}catch{return no('invalid_timezone');}
 const transits=[];
 for(let day=-1;day<=1;day++){const zero=base+day*DAY;let t=zero+(720-4*longitude)*MIN;for(let i=0;i<6;i++)t=zero+(720-4*longitude-sun(t).eq)*MIN;if(format(t,formatter).date===date)transits.push({t,zero});}
 if(transits.length!==1)return no('ambiguous_or_skipped_civil_date');
 const {t:transit,zero}=transits[0],p=latitude*rad;
 // Recompute declination and equation of time at each estimated event.
 function event(side,target){
  let t=transit;
  for(let i=0;i<10;i++){
   const {decl,eq}=sun(t),alt=target(decl);
   const c=(Math.sin(alt)-Math.sin(p)*Math.sin(decl))/(Math.cos(p)*Math.cos(decl));
   if(!Number.isFinite(c)||c<=-1||c>=1)return null;
   const next=zero+(720-4*longitude-eq+side*4*Math.acos(c)/rad)*MIN;
   if(Math.abs(next-t)<1000)return next;
   t=next;
  }
  return null;
 }
 const [fajrAngle,ishaAngle]=METHODS[method];
 const sunrise=event(-1,()=>-.833*rad),sunset=event(1,()=>-.833*rad);
 const raw={fajr:event(-1,()=>-fajrAngle*rad),sunrise,dhuhr:transit,asr:event(1,d=>Math.atan(1/(asrFactor+Math.tan(Math.abs(p-d))))),maghrib:sunset,isha:event(1,()=>-ishaAngle*rad)};
 const warnings=['approximate_not_official','no_terrain_elevation_or_local_offsets','timezone_location_pair_not_verified'];
 if(sunrise===null||sunset===null){warnings.push('polar_or_unresolved_sunrise_sunset');for(const k of ['fajr','sunrise','asr','maghrib','isha'])raw[k]=null;}
 else {
  if(raw.fajr===null||raw.isha===null)warnings.push('twilight_unresolved_no_high_latitude_substitution');
  if(raw.asr!==null&&(raw.asr<=transit||raw.asr>=sunset)){raw.asr=null;warnings.push('asr_unresolved');}
 }
 const events=Object.fromEntries(Object.entries(raw).map(([key,ms])=>[key,ms===null?null:{utc:new Date(Math.round(ms/1000)*1000).toISOString(),...format(ms,formatter)}]));
 return {ok:true,reviewOnly:true,date,timeZone,method,asrFactor,highLatitude,events,warnings};
}
