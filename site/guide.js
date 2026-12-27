const $ = id => document.getElementById(id);
const modes = [
  [
    ['Start with a bare Uno', 'Use the USB data cable to upload zero_wire.ino from the Firmware section. Choose Arduino Uno in Arduino IDE. Unplug USB before adding parts.', [['Board','Connection'],['Uno R3','USB for upload only'],['D8–D13','Leave empty']]],
    ['Plug in the HC-SR04', 'Face the two cans out over the edge. Match all four labels before pressing down. Only use a known low-current module (typically 15 mA, Uno limit 20 mA per pin). For uncertain modules use Full Matrix power.', [['Sensor','Uno'],['VCC','D8 · HIGH'],['TRIG','D9'],['ECHO','D10'],['GND','D11 · LOW']]],
    ['Add the optional LED', 'Twist the short leg onto one resistor lead. Insert the remaining ends as shown below. Keep bare leads apart. If loose, use the built-in L light alone.', [['LED','Uno'],['Long leg (+)','D13'],['Short leg (−)','220 Ω or 330 Ω → GND beside D13']]],
    ['Watch the radar', 'Reconnect USB. Open Serial Monitor and face a book toward the sensor. Move it from 100 to 50 to 15 cm. The bar grows and the LED blinks faster. NO READING means no valid echo.', [['Connection','Setting'],['USB','115200 baud'],['D13','Blink output']]]
  ],
  [
    ['Prepare the breadboard', 'Upload matrix_sentry.ino to the bare Uno over USB, then unplug. Remove all Zero-Wire parts. Each numbered strip has two separate groups of five connected holes. Keep the center trench horizontal.', [['Part','Prepare'],['830-point board','Leave power rails free'],['D0 / D1','D0 free, reserve D1 for lights']]],
    ['Wire the range sensor', 'Place the four pins in separate strips on the right, facing out. Run four Dupont jumpers. Use the actual 5V and GND sockets in this mode.', [['HC-SR04','Uno'],['VCC','5V'],['TRIG','D3'],['ECHO','D2'],['GND','GND']]],
    ['Check the matrix corners', 'Place the matrix across the trench, text at bottom. Pin 1 is lower left. Count 1–8 along the bottom, 9–16 right to left across the top. Test one pair at a time with USB, unplugging between changes. Remove test leads. Stop if the wrong dot lights.', [['Dot','5V via 330 Ω','GND'],['Top left','Pin 9','Pin 13'],['Bottom right','Pin 5','Pin 16']]],
    ['Connect eight rows', 'Run a jumper from each matrix row anode to its Uno socket. These are package pin numbers. Seat jumpers before the display if the body obscures the holes.', [['Row ↓','Matrix pin','Uno'],...[9,14,8,12,1,7,2,5].map((p,i)=>[i+1,p,'D'+(4+i)])]],
    ['Limit each column', 'Bridge the trench on eight unused strips with eight separate 220 Ω or 330 Ω resistors. Wire each column cathode to one end and the listed Uno pin to the other.', [['Column →','Matrix pin','Via resistor'],...[13,3,4,10,6,11,15,16].map((p,i)=>[i+1,p,['D12','D13','A0','A1','A2','A3','A4','A5'][i]])]],
    ...['green','yellow','red'].map((color,i)=>['Add the '+color+' LED', (i===0?'Bring D1 to a spare strip. ':'Branch from the same D1 strip. ')+'Give this LED its own 220 Ω or 330 Ω resistor. Join the short leg to the existing matrix row strip. Keep the LED legs in different strips.', [['Lead','Connection'],['Long (+)','D1 through resistor'],['Short (−)','D'+(4+i)+' / matrix pin '+[9,14,8][i]]]]),
    ['Power up and test', 'Check all eleven resistors and reconnect USB. Move a book toward the sensor. A pulsing dash means no valid echo. D1 drives the lights, so leave Serial Monitor closed.', [['Output','What to expect'],['Green · D4','Clear sweep'],['Yellow · D5','Tracking bars'],['Red · D6','Flashing crosshair']]]
  ]
];
const pad = n => String(n).padStart(2,'0');
const src = (m,i) => 'steps/step-'+pad(i+(m?5:1))+'.webp';
const table = rows => '<table>'+rows.map((r,i)=>{
  const tag = i?'td':'th';
  return '<tr>'+r.map(cell=>'<'+tag+'>'+cell+'</'+tag+'>').join('')+'</tr>';
}).join('')+'</table>';
let mode=0, step=0;
function show(i){
  step=i;
  const list=modes[mode], [title,caption,rows]=list[i];
  $('photo').src=$('zoom').href=src(mode,i);
  $('photo').alt=title;
  $('counter').textContent=(mode?'FULL MATRIX':'ZERO-WIRE')+'  /  '+pad(i+1)+' OF '+pad(list.length);
  $('badge').textContent='STEP '+pad(i+1);
  $('title').textContent=title;
  $('caption').textContent=caption;
  $('table').innerHTML=table(rows);
  $('prev').disabled=!i;
  $('next').textContent=i===list.length-1?'View code ↓':'Next step →';
  [...$('rail').children].forEach((b,j)=>b.setAttribute('aria-current',i===j));
  const active=$('rail').children[i];
  $('rail').scrollLeft=active.offsetLeft-$('rail').children[0].offsetLeft-90;
}
function choose(m){
  mode=m;
  ['zero','matrix','quick','full'].forEach((id,i)=>$(id).setAttribute('aria-pressed',i%2===mode));
  $('rail').replaceChildren(...modes[m].map(([title],i)=>{
    const b=document.createElement('button');
    b.innerHTML='<img alt="" src="'+src(m,i)+'"><span>'+pad(i+1)+'</span>';
    b.setAttribute('aria-label','Step '+(i+1)+' '+title);
    b.onclick=()=>show(i);
    return b;
  }));
  show(0);
  const name=(m?'matrix_sentry':'zero_wire')+'.ino';
  $('file').href=name;
  $('file').textContent=name+' ↓';
  $('copy').disabled=true;
  $('sketch').textContent='Loading…';
  fetch(name).then(r=>{if(!r.ok) throw Error();return r.text()}).then(code=>{
    if(mode===m){
      $('sketch').textContent=code;
      $('copy').disabled=false;
    }
  }).catch(()=>{if(mode===m) $('sketch').textContent='Use the download link above to open the sketch.'});
}
$('zero').onclick=$('quick').onclick=()=>choose(0);
$('matrix').onclick=$('full').onclick=()=>choose(1);
$('next').onclick=()=>step===modes[mode].length-1?location.hash='code':show(step+1);
$('prev').onclick=()=>show(step-1);
$('reference').innerHTML=modes.map((list,m)=>'<details><summary>'+(m?'Full Matrix · sensor, rows, columns and lights':'Zero-Wire · sensor and LED')+'</summary>'+list.slice(1,-1).map(([title,caption,rows])=>'<h3>'+title+'</h3><p>'+caption+'</p>'+table(rows)).join('')+'</details>').join('');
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
choose(0);
