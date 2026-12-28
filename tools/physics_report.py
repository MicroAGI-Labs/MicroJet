#!/usr/bin/env python3
"""Writes docs/PHYSICS.md: the flight model against published A350-900 figures. Needs build/fdm/fdm_test."""
import re,subprocess
out=subprocess.run(['nice','./build/fdm/fdm_test','-v'],capture_output=True,text=True).stdout
P=[l for l in out.splitlines() if l.startswith(('PASS','FAIL'))]; val={}
for l in P:
    m=re.match(r'(?:PASS|FAIL)\s+(.*?)\s{2,}(-?[\d.]+)\s',l)
    if m: val[m.group(1)]=float(m.group(2))
AC='Airbus Airport Planning'; T=[ # test name, label, published, unit, source, relation to the model
('static take-off thrust SL ISA','Take-off thrust per engine, sea level',374.5,'kN','EASA TCDS E.111','input'),
('take-off fuel flow per engine','Fuel flow per engine, take-off',2.819,'kg/s','ICAO databank 18RR079','check'),
('fuel flow per engine at 85 % rated thrust','Fuel flow per engine, 85 % thrust',2.306,'kg/s','ICAO databank 18RR079','check'),
('fuel flow per engine at 30 % rated thrust','Fuel flow per engine, 30 % thrust',.801,'kg/s','ICAO databank 18RR079','check'),
('VLS (CONF FULL) at MLW 207 t','Final approach speed at 207 t',140,'kt',AC+' 1-1','input'),
('take-off field length 170 t, 0 ft, ISA+15','Take-off field length, 170 t, ISA+15',1671,'m',AC+' 3-3-0','tuned'),
('take-off field length 220 t, 0 ft, ISA+0','Take-off field length, 220 t',1824,'m',AC+' 3-3-0','tuned'),
('take-off field length 240 t, 0 ft, ISA+0','Take-off field length, 240 t',1988,'m',AC+' 3-3-0','tuned'),
('take-off field length 260 t, 0 ft, ISA+0','Take-off field length, 260 t',2353,'m',AC+' 3-3-0','tuned'),
('take-off field length 280 t, 0 ft, ISA+0','Take-off field length, 280 t',2836,'m',AC+' 3-3-0','tuned'),
('take-off field length 250 t, 0 ft, ISA+15','Take-off field length, 250 t, ISA+15',2267,'m',AC+' 3-3-0','tuned'),
('take-off field length 220 t, 4000 ft, ISA+0','Take-off field length, 220 t, 4000 ft',1996,'m',AC+' 3-3-0','check'),
('take-off field length 245 t, 4000 ft, ISA+0','Take-off field length, 245 t, 4000 ft',2501,'m',AC+' 3-3-0','check'),
('take-off field length 190 t, 6000 ft, ISA+0','Take-off field length, 190 t, 6000 ft',1831,'m',AC+' 3-3-0','check'),
('take-off field length 230 t, 6000 ft, ISA+0','Take-off field length, 230 t, 6000 ft',2459,'m',AC+' 3-3-0','check'),
('take-off field length 215 t, 8000 ft, ISA+0','Take-off field length, 215 t, 8000 ft',2427,'m',AC+' 3-3-0','check'),
('range, max payload 53.7 t, TOW 280 t','Range, 53.7 t payload',5800,'nm',AC+' 3-2-1','tuned'),
('range, 30.9 t payload (325 pax), TOW 280 t','Range, 325 passengers',8000,'nm',AC+' 3-2-1','tuned'),
('range, 25 t payload','Range, 25 t payload',8550,'nm',AC+' 3-2-1','tuned'),
('certified fuel economy','Fuel per km, mean of three weights',6.486,'kg/km','EASA CO2 database, 1.650 at 283 t, floor area 300 m2 (E)','tuned'),
('landing field length 157.5 t','Landing field length, 157.5 t',1615,'m',AC+' 3-4','tuned'),
('landing field length 185.7 t','Landing field length, 185.7 t',1825,'m',AC+' 3-4','tuned'),
('landing field length 205.0 t, 0 ft','Landing field length, 205 t',1974,'m',AC+' 3-4','tuned'),
('landing field length 205.0 t, 2000 ft','Landing field length, 205 t, 2000 ft',2076,'m',AC+' 3-4','check'),
('nose gear turn radius R3 at 20 deg steering','Nose gear turn radius, 20° steering',86.0,'m',AC+' 4-2','input'),
('nose gear turn radius R3 at 72 deg steering','Nose gear turn radius, 72° steering',31.6,'m',AC+' 4-2','input'),
('wing-tip radius R4 at max steering','Wing tip radius, full steering',47.0,'m',AC+' 4-2','input'),
('main gear load share at 283 t','Load on the main gear, 283 t, CG 29.5 %',92.54,'%',AC+' 7-2','input'),
('max roll rate, full stick','Roll rate, full sidestick',15,'°/s','Airbus normal law','input')]
rows=[];dev=[]
for n,lab,p,u,src,rel in T:
    k=[x for x in val if x.startswith(n)]
    if not k: raise SystemExit('missing test: '+n)
    v=val[k[0]];d=100*(v/p-1);dev.append((abs(d),rel));f='%.3f' if p<10 else '%.1f' if p<1000 else '%.0f'
    rows.append(f'| {lab} | {f%p} {u} | {f%v} {u} | {d:+.1f} % | {rel} | {src} |')
# the other aircraft: what the last run of tools/ty.sh of each type left in logs/. The accepted range lies evenly round the published figure
import glob,os
def others():
    R=[]
    for t in 'a350-1000 a330-200 a330-300 a330-800 a330-900 a340-200 a340-300 a340-500 a340-600 a380-800'.split():
        s=''.join(open(f).read() for f in [f'logs/ty_{t}_{k}.txt' for k in 'stance turn fuel engine speeds climbout landing climb autoland hand range sar tofl surface'.split() if os.path.exists(f'logs/ty_{t}_{k}.txt')]); D={k:[] for k in ('take-off field length','landing field length','range with','VLS (CONF FULL)','turn radius','certified fuel economy')}
        for l in s.splitlines():
            for k in D:
                m=re.match(r'(PASS|FAIL)\s+'+re.escape(k)+r'.*?\s{2,}(-?[\d.e+]+)\s+(-?[\d.e+]+) \.\. (-?[\d.e+]+)',l)
                if m: v,a,b=map(float,m.groups()[1:]); c=a/.92 if k.startswith('take-off') else (a+b)/2; D[k].append(100*(v/c-1))
        f=lambda k:f'{sum(map(abs,D[k]))/len(D[k]):.1f} % / {max(map(abs,D[k])):.1f} % ({len(D[k])})' if D[k] else '-'
        n=len(re.findall('^PASS',s,re.M)); q=len(re.findall('^FAIL',s,re.M)); R.append(f"| {t.upper()} | "+' | '.join(f(k) for k in D)+f' | {n} of {n+q} |')
    return '\n'.join(R)
ch=[a for a,r in dev if r=='check']; ok=sum(l.startswith('PASS') for l in P)
open('docs/PHYSICS.md','w').write(f'''# Flight model against published A350-900 figures

Written by `tools/physics_report.py` from the physics tests ({ok} of {len(P)} pass).

* **check**: nothing in the model was adjusted to this figure. Those at high airports come from the same Airbus charts as the tuned sea-level ones, so they test the effect of altitude only.
* **tuned**: an uncertain parameter (drag, the slip the anti-skid holds, thrust gain with speed) was chosen so that this group of figures fits.
* **input**: the figure, or the geometry that decides it, went into the model.

| quantity | published | this simulator | difference | relation | source |
|---|---|---|---|---|---|
'''+'\n'.join(rows)+f'''

The {len(ch)} checks differ by {sum(ch)/len(ch):.1f} % on average, {max(ch):.1f} % at most.

## The other aircraft
Difference from the charts of the Airbus airport manuals, mean / largest (number of figures). Four uncertain numbers of each type (drag clean and with flaps, tyre slip under the anti-skid, thrust loss with speed) were chosen so that take-off, landing and range fit; approach speed and turn radii follow from figures that went into the model. So this shows how well one set of numbers fits all weights, heights and temperatures; it is not an independent proof. A340-200 and -300: the take-off chart was raised by 7 %, because it is that much shorter than the flight-manual distances in the BEA report on F-GLZU; the simulator flies that case with -0.4 % (lift-off) and -0.6 % (35 ft), and is longer than the raised chart at heavy weights.

| aircraft | take-off length | landing length | range | approach speed | turn radii | certified fuel per km | all tests passed |
|---|---|---|---|---|---|---|---|
{others()}

## A second check, reported by others
Pitch angle at the moment of lift-off, flown by the co-pilot in calm air at Geneva: 7.3° at 212 t, 7.8° at 250 t, 8.5° at 280 t (4.0° at 170 t, where flaps 2 are used). iniBuilds, the maker of an A350 for Microsoft Flight Simulator, [reports](https://msfsaddons.com/2026/12/12/inibuilds-a350-v2-welcome-video-control-response-msfs-2024/) roughly 7° at medium weight from a full-flight simulator. Nothing here was adjusted to it. It is a second-hand figure without weight or flap setting, so it is only a rough check.

## Fuel economy: an error found on 25 December
The [EASA CO2 database](https://www.easa.europa.eu/en/domains/environment/easa-aeroplane-co2-emissions-database-0) gives the certified fuel per km of the A350-900, A350-1000, A330-800 and A330-900 (ICAO Annex 16 Volume III: three weights, best level and speed). It had not been used before, and against it the A350-900 used 8 % too little fuel in the cruise, the A350-1000 5 % and the A330neo 3 %. The range test had hidden this: it flew the 200 nm diversion at Mach 0.85 at FL250 and so kept too much fuel in reserve. Lift-dependent drag and the drag rise were raised for all types and the clean drag fitted again; flap drag was left alone. The certificate divides by a power (0.24) of the cabin floor area, which is not published: 300, 341, 250 and 280 m2 are estimates, and 3 % in the area changes the result by 0.7 %. After this the figure is an input for the A350-900 and A330neo; for the A350-1000 it is nearly a free check, because its drag hardly had to be changed.

## What this does not show
* Handling (control feel, Dutch roll) rests on general wide-body data (NASA CR-2144 for the 747, DATCOM-type estimates). Airbus does not publish derivatives or control-law gains. The flare is checked against three landings read from flight recorders in accident reports (A350-1000 Heathrow 2022, A350-900 Johannesburg 2021, A330-300 Taipei 2016): flown with the recorded stick, the simulator has to follow height, attitude and elevator (`fdm_test recorded`).
* No comparison with Microsoft Flight Simulator: there is no Mac version (it can only be streamed with a subscription), and no measured performance figures for its A350 were found. Whether this model is more accurate than that one is open.

Origin of every parameter: `aircraft/a350-900/fdm/SOURCES.md`.
''')
print('\n'.join(rows)); print('checks: mean %.1f %%, max %.1f %%'%(sum(ch)/len(ch),max(ch)))
