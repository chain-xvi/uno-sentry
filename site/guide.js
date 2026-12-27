const $ = id => document.getElementById(id);
const steps = [
  ['Find the header gap',
   'Place the bare Uno with USB-B on your right. Locate the gap between 7 and 8 along the near edge. If the previous sketch is unknown, upload the default sketch to the bare board first. Unplug USB.',
   [['Digital pins','Use'],['D5–D7 · amber','Optional KY-008'],['D8–D11 · mint','HC-SR04']]],
  ['Seat the HC-SR04',
   'Face the silver cans out over the edge. Match all four labels and press straight down. Check sensor specs first. Typical draw is 15 mA. Both supply pins have a 20 mA limit. Stop if peak current is unknown or the module needs a full regulated 5 V.',
   [['Sensor','Uno'],['VCC','D8 · HIGH'],['TRIG','D9 · output'],['ECHO','D10 · input'],['GND','D11 · LOW']]],
  ['Check the KY-008 fit',
   'Leave it unplugged for the hand test. This isolated view shows pin order only. Upright boards can overlap and the illustrated laser points up. Use the onboard LED unless clearance, peak current and eye safety are verified. Never aim at eyes or reflective surfaces.',
   [['Optional laser','Uno'],['S','D5 · pulse output'],['Middle','D6 · floating INPUT'],['−','D7 · OUTPUT LOW']]],
  ['Upload and wave',
   'With the laser removed, connect USB-B to your Mac. Paste the sketch in Arduino IDE, choose Arduino Uno and the USB port, then Upload. Open Serial Monitor and wave a hand at 15–25 cm. Watch the bar grow and the L LED light. NO ECHO means no valid reading.',
   [['Monitor','Expected result'],['USB serial','115200 baud'],['2 to under 30 cm','[TARGET LOCK]'],['30–400 cm','[CLEAR]']]]
];
const pad = n => String(n).padStart(2,'0');
const src = i => 'steps/step-'+pad(i+1)+'.webp';
const table = rows => '<table>'+rows.map((r,i)=>{
  const tag = i?'td':'th';
  return '<tr>'+r.map(cell=>'<'+tag+'>'+cell+'</'+tag+'>').join('')+'</tr>';
}).join('')+'</table>';
let step = 0;
function show(i) {
  step = i;
  const [title,caption,rows] = steps[i];
  $('photo').src = $('zoom').href = src(i);
  $('photo').alt = title;
  $('counter').textContent = 'STEP '+pad(i+1)+' OF 04';
  $('title').textContent = title;
  $('caption').textContent = caption;
  $('table').innerHTML = table(rows) + (i===2?'<a href="#safety">Check laser safety and LED swap ↓</a>':'');
  $('prev').disabled = i===0;
  $('next').textContent = i===3?'View code ↓':'Next step →';
  [...$('rail').children].forEach((b,j)=>b.setAttribute('aria-current',i===j));
}
steps.forEach(([title],i)=>{
  const b = document.createElement('button');
  b.innerHTML = '<img alt="" src="'+src(i)+'"><span>'+pad(i+1)+'</span>';
  b.setAttribute('aria-label','Step '+(i+1)+' '+title);
  b.onclick = ()=>show(i);
  $('rail').append(b);
});
$('next').onclick = ()=>{
  if(step===3) location.hash='code';
  else move(1);
};
$('prev').onclick = ()=>move(-1);
function move(dir) {
  show(step+dir);
  if(innerWidth<=800) $('rail').scrollIntoView();
}
$('reference').innerHTML = steps.slice(1,3).map(s=>table(s[2])).join('');
show(0);
fetch('zero_wire.ino').then(r=>{
  if(!r.ok) throw Error();
  return r.text();
}).then(code=>{
  $('sketch').textContent=code;
  $('copy').disabled=false;
}).catch(()=>{ $('sketch').textContent='Use the download link above to open the sketch.'; });
$('copy').onclick=async()=>{
  try{
    await navigator.clipboard.writeText($('sketch').textContent);
    $('copy').textContent='Copied ✓';
  }catch{
    getSelection().selectAllChildren($('sketch'));
    $('copy').textContent='Press Ctrl/Cmd+C';
  }
  setTimeout(()=>$('copy').textContent='Copy code',2200);
};
