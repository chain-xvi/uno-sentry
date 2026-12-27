const $ = id => document.getElementById(id);
const steps = [
  ['Find the header gap',
   'Place the bare Uno with USB-B on your right. Locate the gap between 7 and 8 along the near edge. If the previous sketch is unknown, upload the default sketch to the bare board first. Unplug USB.',
   [['Digital pins','Use'],['D5–D7 · amber','KY-008'],['D8–D11 · mint','HC-SR04']]],
  ['Seat the HC-SR04',
   'Face the silver cans out over the edge. Match all four labels and press straight down. Check sensor specs first. Typical draw is 15 mA. Both supply pins have a 20 mA limit. Stop if peak current is unknown or the module needs a full regulated 5 V.',
   [['Sensor','Uno'],['VCC','D8 · HIGH'],['TRIG','D9 · output'],['ECHO','D10 · input'],['GND','D11 · LOW']]],
  ['Seat the KY-008',
   'The laser is enabled by default. With USB unplugged, match all three pins. This view isolates the laser for clarity. Only seat it if both boards fit freely and the laser draws 20 mA or less, including startup. Secure its aim toward a matte wall below eye level, away from eyes and reflections.',
   [['KY-008','Uno'],['S','D5 · follows L LED'],['Middle','D6 · floating INPUT'],['−','D7 · OUTPUT LOW']]],
  ['Test the 20-second hold',
   'Connect USB-B to your Mac. Select Arduino Uno and its USB port in Arduino IDE, then upload the sketch. Open Serial Monitor at 115200 baud. Outside the beam, move a flat target from 75 to 35 cm, then to 15 cm. Watch the blink speed up. Hold still for 20 seconds to see [IDLE].',
   [['Condition','Serial Monitor'],['20 s still','[IDLE]'],['Active · ≥50 cm or no echo','[SOLID ON]'],['20 to under 50 cm','[1S BLINK]'],['Under 20 cm','[FAST STROBE]']]]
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
function copyButton(button, source) {
  const label = button.textContent;
  let reset;
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(source.textContent);
      button.textContent = 'Copied ✓';
    } catch {
      getSelection().selectAllChildren(source);
      button.textContent = 'Press Ctrl/Cmd+C';
    }
    clearTimeout(reset);
    reset = setTimeout(() => { button.textContent = label; }, 2200);
  };
}
copyButton($('copy'), $('sketch'));
copyButton($('copy-cli'), $('cli'));
