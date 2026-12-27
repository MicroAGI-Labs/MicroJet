#!/usr/bin/env python3
"""Helpers of tools/install_pad.sh:  device <json of devicectl> | team (Xcode settings on stdin) | project <dir> <bundle id> <team> memory|plain | plist <from> <to> <bundle id>"""
import json, os, plistlib, sys
MEM = 'com.apple.developer.kernel.increased-memory-limit'
def device(p):
    import os; k = 'iphone' if os.environ.get('KIND') == 'iphone' else 'ipad'; K = {'ipad': 'iPad', 'iphone': 'iPhone'}[k]; O = {'ipad': 'iPadOS', 'iphone': 'iOS'}[k]
    try: d = json.load(open(p))['result']['devices']
    except Exception: d = []
    g = lambda x, *k: g(x.get(k[0]) or {}, *k[1:]) if len(k) > 1 else x.get(k[0])
    pads = [x for x in d if g(x, 'hardwareProperties', 'reality') != 'simulated' and k in str(g(x, 'hardwareProperties', 'deviceType')).lower()]; on = [x for x in pads if g(x, 'connectionProperties', 'pairingState') == 'paired' and g(x, 'connectionProperties', 'tunnelState') != 'unavailable']
    if not pads: print(f'no {K} found: connect it with the cable, unlock it and tap Trust'); return 1
    if not on: print(f'the {K} is known but not connected: cable in, unlock it, tap Trust'); return 1
    x = on[0]; v = str(g(x, 'deviceProperties', 'osVersionNumber') or '0'); dev = g(x, 'deviceProperties', 'developerModeStatus')
    if int(v.split('.')[0]) < 18: print(f'{O} {v} is too old, 18 is needed'); return 1
    if dev == 'disabled': print(f'Developer Mode is off: {K} > Settings > Privacy & Security > Developer Mode'); return 1
    cap = g(x, 'hardwareProperties', 'internalStorageCapacity') or 0; print(g(x, 'hardwareProperties', 'udid'), g(x, 'hardwareProperties', 'marketingName') or K, f'{O} {v}', f'{round(cap / 1e9)} GB' if cap else ''); return 0
def team():
    try: s = plistlib.loads(sys.stdin.buffer.read())
    except Exception: return 1
    out = []
    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get('teamID'), str): out.append((bool(x.get('isFreeProvisioningTeam')), x['teamID']))
            [walk(v) for v in x.values()]
        elif isinstance(x, list): [walk(v) for v in x]
    [walk(v) for k, v in s.items() if 'ProvisioningTeam' in k]
    if out: print(sorted(out)[0][1])                                     # a paid team before a free one
    return 0 if out else 1
def project(d, bid, tm, mem):
    os.makedirs(d + '/Stub.xcodeproj'); open(d + '/main.m', 'w').write('#import <UIKit/UIKit.h>\n@interface D:UIResponder<UIApplicationDelegate>\n@end\n@implementation D\n@end\nint main(int n,char**v){@autoreleasepool{return UIApplicationMain(n,v,nil,@"D");}}\n')
    plistlib.dump({MEM: True} if mem == 'memory' else {}, open(d + '/Stub.entitlements', 'wb'))
    st = {'PRODUCT_NAME': 'Stub', 'OTHER_LDFLAGS': '-framework UIKit -framework Foundation', 'PRODUCT_BUNDLE_IDENTIFIER': bid, 'DEVELOPMENT_TEAM': tm, 'CODE_SIGN_STYLE': 'Automatic', 'CODE_SIGN_ENTITLEMENTS': 'Stub.entitlements', 'SDKROOT': 'iphoneos', 'IPHONEOS_DEPLOYMENT_TARGET': '18.0', 'TARGETED_DEVICE_FAMILY': '1,2', 'GENERATE_INFOPLIST_FILE': 'YES', 'INFOPLIST_KEY_UILaunchScreen_Generation': 'YES', 'ENABLE_DEBUG_DYLIB': 'NO', 'CLANG_ENABLE_OBJC_ARC': 'YES'}
    I = {n: '%024X' % (0x5B0000 + i) for i, n in enumerate(('proj', 'grp', 'src', 'ent', 'app', 'bf', 'ph', 'tgt', 'cl1', 'cl2', 'c1', 'c2'))}
    o = {'proj': {'isa': 'PBXProject', 'attributes': {'LastUpgradeCheck': '2600'}, 'buildConfigurationList': I['cl1'], 'compatibilityVersion': 'Xcode 14.0', 'developmentRegion': 'en', 'hasScannedForEncodings': '0', 'knownRegions': ['en', 'Base'], 'mainGroup': I['grp'], 'projectDirPath': '', 'projectRoot': '', 'targets': [I['tgt']]},
         'grp': {'isa': 'PBXGroup', 'children': [I['src'], I['ent'], I['app']], 'sourceTree': '<group>'},
         'src': {'isa': 'PBXFileReference', 'lastKnownFileType': 'sourcecode.c.objc', 'path': 'main.m', 'sourceTree': '<group>'}, 'ent': {'isa': 'PBXFileReference', 'lastKnownFileType': 'text.plist.entitlements', 'path': 'Stub.entitlements', 'sourceTree': '<group>'},
         'app': {'isa': 'PBXFileReference', 'explicitFileType': 'wrapper.application', 'includeInIndex': '0', 'path': 'Stub.app', 'sourceTree': 'BUILT_PRODUCTS_DIR'},
         'bf': {'isa': 'PBXBuildFile', 'fileRef': I['src']}, 'ph': {'isa': 'PBXSourcesBuildPhase', 'buildActionMask': '2147483647', 'files': [I['bf']], 'runOnlyForDeploymentPostprocessing': '0'},
         'tgt': {'isa': 'PBXNativeTarget', 'buildConfigurationList': I['cl2'], 'buildPhases': [I['ph']], 'buildRules': [], 'dependencies': [], 'name': 'Stub', 'productName': 'Stub', 'productReference': I['app'], 'productType': 'com.apple.product-type.application'},
         'cl1': {'isa': 'XCConfigurationList', 'buildConfigurations': [I['c1']], 'defaultConfigurationIsVisible': '0', 'defaultConfigurationName': 'Debug'}, 'cl2': {'isa': 'XCConfigurationList', 'buildConfigurations': [I['c2']], 'defaultConfigurationIsVisible': '0', 'defaultConfigurationName': 'Debug'},
         'c1': {'isa': 'XCBuildConfiguration', 'name': 'Debug', 'buildSettings': {}}, 'c2': {'isa': 'XCBuildConfiguration', 'name': 'Debug', 'buildSettings': st}}
    plistlib.dump({'archiveVersion': '1', 'classes': {}, 'objectVersion': '56', 'objects': {I[k]: v for k, v in o.items()}, 'rootObject': I['proj']}, open(d + '/Stub.xcodeproj/project.pbxproj', 'wb')); return 0
def plist(a, b, bid):
    s = plistlib.load(open(a, 'rb')); t = plistlib.load(open(b, 'rb')); t['CFBundleIdentifier'] = bid
    for k, v in s.items():
        if k.startswith('DT') or k in ('CFBundleSupportedPlatforms', 'BuildMachineOSBuild'): t[k] = v
    t.pop('LSMinimumSystemVersion', None); plistlib.dump(t, open(b, 'wb')); return 0
if __name__ == '__main__': sys.exit(globals()[sys.argv[1]](*sys.argv[2:]))
