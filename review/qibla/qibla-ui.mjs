import {qiblaBearing} from './qibla-core.mjs';
const form=document.getElementById('qibla-form'),lat=document.getElementById('latitude'),lon=document.getElementById('longitude'),manual=document.getElementById('calculate'),gps=document.getElementById('gps'),clear=document.getElementById('clear'),status=document.getElementById('result');
let revision=0;
const messages={invalid:'Geçerli enlem ve boylam girin.',pole:'Kutup yakınında güvenilir kuzey yönü verilemiyor.',near_kaaba:'Kâbe yakınında bu yaklaşık model yeterli değil.',near_antipode:'Kâbe’nin karşı noktasına yakın; tek güvenilir yön gösterilemiyor.',low_accuracy:'Konum doğruluğu yetersiz. Manuel doğrulanmış koordinat kullanın.'};
function show(a,b,accuracy=0,fromGps=false){
  const r=qiblaBearing(a,b,accuracy);
  if(!r.ok){status.textContent=messages[r.reason];return;}
  const degrees=(Math.round(r.degrees*10)/10)%360;
  status.textContent='Yaklaşık '+degrees.toFixed(1)+'° — gerçek kuzeyden saat yönünde. '+(fromGps?'GPS bildirilen doğruluk: '+Math.round(accuracy)+' m. ':'')+'Manyetik pusula veya canlı cihaz yönü değildir.';
}
function cancelPending(){revision++;gps.disabled=!navigator.geolocation||!window.isSecureContext;}
form.addEventListener('submit',e=>{e.preventDefault();cancelPending();if(!form.checkValidity()){form.reportValidity();status.textContent=messages.invalid;return;}show(lat.valueAsNumber,lon.valueAsNumber);});
gps.addEventListener('click',()=>{
  if(!navigator.geolocation||!window.isSecureContext){status.textContent='Bu ortamda güvenli GPS kullanılamıyor.';return;}
  const token=++revision;gps.disabled=true;status.textContent='Konum izni bekleniyor…';
  try{navigator.geolocation.getCurrentPosition(pos=>{if(token!==revision)return;gps.disabled=false;const c=pos.coords;show(c.latitude,c.longitude,c.accuracy,true);},()=>{if(token!==revision)return;gps.disabled=false;status.textContent='Konum alınamadı. Manuel giriş kullanılabilir.';},{enableHighAccuracy:true,timeout:10000,maximumAge:0});}
  catch{if(token===revision){gps.disabled=false;status.textContent='Konum alınamadı. Manuel giriş kullanılabilir.';}}
});
clear.addEventListener('click',()=>{cancelPending();form.reset();status.textContent='Sonuç temizlendi.';lat.focus();});
manual.disabled=false;clear.disabled=false;gps.disabled=!navigator.geolocation||!window.isSecureContext;
