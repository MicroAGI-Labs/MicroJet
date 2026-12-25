"""glTF materials.  Texture sets are produced by textures.py / livery.py; livery textures live in liveries/<name>/ and share UVs."""
def tx(f,**k): return dict(tex=f,**k)
def m(rgb,rough,metal=0.,alpha=1.,**k):
    d=dict(pbrMetallicRoughness=dict(baseColorFactor=[*rgb,alpha],metallicFactor=metal,roughnessFactor=rough)); d.update(k)
    if alpha<1: d['alphaMode']='BLEND'
    return d
def pbr(base,mr,normal,nscale=1.,coat=0.,**k):
    d=dict(pbrMetallicRoughness=dict(baseColorTexture=tx(base),metallicRoughnessTexture=tx(mr),metallicFactor=1.,roughnessFactor=1.),normalTexture=tx(normal,scale=nscale)); d.update(k)
    if coat: d['extensions']=dict(KHR_materials_clearcoat=dict(clearcoatFactor=coat,clearcoatRoughnessFactor=.05))
    return d
def emis(rgb,k): return dict(emissiveFactor=list(rgb),extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
def table(liv='liveries/microjet/',tex='textures/',plain=False):
    P=lambda b,n,c=(.86,.87,.88): m(c,.28) if plain else pbr(liv+b+'_basecolor.jpg',tex+n+'_orm.jpg',tex+n+'_normal.png')
    T=dict(paint_fuselage=P('fuselage','fuselage'),paint_wing=P('wing','wing',(.62,.65,.68)),paint_tail=P('tail','tail'),paint_nacelle=P('nacelle','nacelle'),
     paint_wing2=m((.62,.65,.68),.33),paint_pylon=m((.72,.74,.76),.35),paint_grey=m((.62,.65,.67),.38),wing_cove=m((.50,.53,.55),.55),tail_cove=m((.055,.06,.07),.6),cockpit_lining=m((.030,.031,.034),.85),primer_bay=m((.60,.64,.55),.6),bay_dark=m((.16,.17,.16),.8),door_jamb=m((.30,.31,.32),.6),door_inner=m((.55,.57,.58),.6),
     cockpit_frame=m((.025,.026,.028),.45),window_seal=m((.035,.036,.04),.55),glass_cockpit=m((.012,.016,.02),.02,0.,.38),
     glass_cabin=m((.03,.035,.045),.05) if plain else dict(pbrMetallicRoughness=dict(baseColorTexture=tx(tex+'cabin_windows.png'),metallicFactor=0.,roughnessFactor=.05),emissiveTexture=tx(tex+'cabin_windows_emissive.png'),**emis((1,1,1),2.5)),
     metal_le=m((.80,.81,.82),.18,1.),metal_bare=m((.72,.72,.73),.30,1.),metal_dark=m((.22,.22,.23),.42,.9),titanium_nozzle=m((.52,.47,.42),.32,1.),titanium_plug=m((.40,.34,.29),.38,1.),exhaust_dark=m((.05,.045,.04),.75,.4),
     fan_blade=m((.42,.43,.45),.30,.95),fan_case=m((.10,.105,.11),.55,.2),fan_blur=dict(pbrMetallicRoughness=dict(baseColorTexture=tx(tex+'fan_blur.png'),metallicFactor=.6,roughnessFactor=.4),alphaMode='BLEND',doubleSided=True) if not plain else m((.3,.3,.32),.4,.6,.6),
     spinner=m((.03,.03,.033),.30) if plain else dict(pbrMetallicRoughness=dict(baseColorTexture=tx(tex+'spinner.png'),metallicFactor=0.,roughnessFactor=.32)),acoustic_liner=m((.50,.51,.52),.62) if plain else dict(pbrMetallicRoughness=dict(baseColorTexture=tx(tex+'liner.png'),metallicFactor=.15,roughnessFactor=.6)),
     cascade=m((.30,.31,.32),.5,.8),core_cowl=m((.60,.58,.55),.36,1.),
     gear_paint=m((.70,.72,.73),.32),gear_dark=m((.13,.135,.14),.5,.3),chrome_oleo=m((.93,.93,.94),.06,1.),steel=m((.56,.57,.58),.30,1.),rim_paint=m((.78,.79,.80),.34),brake_carbon=m((.06,.06,.065),.7,.1),rubber_tyre=m((.028,.028,.030),.78) if plain else dict(pbrMetallicRoughness=dict(baseColorTexture=tx(tex+'tyre.jpg'),metallicFactor=0.,roughnessFactor=.80)),
     hose_black=m((.02,.02,.022),.5),brass=m((.62,.48,.22),.35,1.),cable=m((.55,.10,.05),.5),rubber_seal=m((.04,.04,.042),.7),
     probe_metal=m((.62,.60,.57),.28,1.),static_wick=m((.045,.045,.05),.5),decals=m((.05,.06,.09),.4,0.,.0) if plain else dict(pbrMetallicRoughness=dict(baseColorTexture=tx(liv+'decals.png'),metallicFactor=0.,roughnessFactor=.32),alphaMode='MASK',alphaCutoff=.5),antenna_white=m((.86,.87,.88),.35),
     lens_clear=m((.92,.95,1.),.03,0.,.22),light_reflector=m((.92,.92,.92),.08,1.),light_white=m((1,1,1),.2,**emis((1,1,.96),12)),light_taxi=m((.95,.97,1.),.05,**emis((1,.97,.9),14)),light_landing=m((.95,.97,1.),.05,**emis((1,.97,.9),20)),light_scan=m((.95,.97,1.),.05,**emis((1,.95,.86),12)),light_logo=m((.95,.97,1.),.05,**emis((1,.95,.86),12)),light_strobe=m((.50,.52,.55),.16,1.,**emis((.92,.96,1),30)),light_red=m((.26,.006,.006),.10,**emis((1,.02,.01),10)),light_green=m((.0,.17,.055),.10,**emis((.02,1,.22),10)),light_beacon=m((.60,.03,.02),.10,**emis((1,.04,.02),10)))
    return T
