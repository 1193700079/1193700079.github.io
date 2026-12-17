// Replay only recorded schedules. The reference competes in every group.
(async () => {
  const box = document.getElementById("s5-replay");
  if (!box) return;
  const result = box.querySelector("[data-message]");
  try {
    const response = await fetch("/assets/blog/s5000/screen.json");
    if (!response.ok) throw new Error("screen");
    const groups = (await response.json()).groups;
    const suite = box.querySelector("[data-suite]");
    const gate = box.querySelector("[data-gate]");
    const ticks = ["不检查", "原子能量", "力", "原始梯度", "第 6,000 步", "第 12,000 步"];
    const out = (id, text) => { box.querySelector("[data-stat="+id+"]").textContent = text; };
    const sets = {};
    for (const [name, group] of Object.entries(groups)) {
      suite.add(new Option(name, name));
      const base = group.base;
      sets[name] = Object.entries(group).map(([id, r]) => {
        const windows = [0,4,8].map(i => r.windows.slice(i,i+4).reduce((a,b)=>a+b,0)/4);
        const time = Math.cbrt(windows[0]*windows[1]*windows[2]);
        const checks = [...r.diffs.map(x => x===0), r.warm===base.warm, r.sha===base.sha];
        const missed = checks.indexOf(false);
        return {id,time,cut:missed<0?5:missed,drift:!checks[4]};
      }).sort((a,b) => a.time-b.time || a.id.localeCompare(b.id));
    }
    function render() {
      const level = Number(gate.value);
      const all = Object.values(sets);
      const rows = sets[suite.value];
      const winner = (s, threshold) => s.find(x => x.cut >= threshold);
      const fastest = rows[0];
      const pick = winner(rows,level);
      const survivors = all.flat().filter(x => x.id!=="base" && x.cut>=level);
      out("kept",survivors.length);
      out("drift",survivors.filter(x=>x.drift).length);
      out("changes",all.filter(s=>winner(s,level).id!==winner(s,5).id).length);
      result.textContent = "选中 "+pick.id+"，"+pick.time.toFixed(3)+" μs/步。相对组内最短步时增加 "+
        ((pick.time/fastest.time-1)*100).toFixed(3)+"%。";
      const body=box.querySelector("tbody");
      body.replaceChildren();
      for (const item of rows) {
        const line=body.insertRow();
        if (item===pick) line.className="s5-picked";
        const status=item.cut<level ? "排除" : item===pick ? "选中" : "保留";
        for(const value of [item.id,item.time.toFixed(3),item.cut===5?"未检出":ticks[item.cut+1],status]) {
          line.insertCell().textContent=value;
        }
      }
    }
    suite.value = "A08-sm";
    suite.addEventListener("change",render);
    gate.addEventListener("change",render);
    render();
    box.hidden=false;
  } catch {
    box.hidden=true; // The full result table and offline replay remain in the text.
  }
})();
