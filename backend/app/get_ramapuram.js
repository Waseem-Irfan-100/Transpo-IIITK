const fs = require('fs');
const data = JSON.parse(fs.readFileSync('trips_full.json'));
const r = data.filter(t => t.stop === 'Ramapuram');
r.sort((a,b)=>a.arrival_time.localeCompare(b.arrival_time));
r.forEach(t => { 
  if(t.note && !t.note.includes('Pala')) {
    const dest = t.note.replace(/[\(\)]/g, '').split(',')[0].trim();
    const isKSRTC = t.operator.includes('KSRTC');
    console.log(`{ time: "${t.arrival_time}", operator: "${t.operator}", type: "${isKSRTC ? 'ksrtc' : 'private'}", busClass: "${t.class}", destination: "${dest}", note: "${t.note}" },`);
  }
});
