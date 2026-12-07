#!/usr/bin/env python3
"""Patch the 7.3.1 source checkout, never the installed application."""
import argparse
import collections
import copy
import json
from pathlib import Path
import re
import subprocess
import sys

TAG = 'mac-7.3.1'
LANG = 'zh-Hans'
FILES = '''Mac/MainMenu/mul.lproj/MainMenu.xcstrings
Shared/Localizable.xcstrings
Mac/Preferences/General/mul.lproj/GeneralPreferencesView.xcstrings
Mac/Preferences/Appearance/mul.lproj/AppearancePreferencesView.xcstrings
Mac/Preferences/Advanced/mul.lproj/AdvancedPreferencesView.xcstrings
Mac/Preferences/Timeline/mul.lproj/TimelinePreferencesView.xcstrings
Mac/AccountStats/mul.lproj/AccountStatsWindow.xcstrings
Mac/ActivityLog/mul.lproj/ActivityLogWindow.xcstrings
Mac/CurrentActivity/mul.lproj/CurrentActivityWindow.xcstrings
Mac/Dinosaurs/mul.lproj/DinosaursWindow.xcstrings
Mac/ErrorLog/mul.lproj/ErrorLogWindow.xcstrings
Mac/Inspector/mul.lproj/FeedInspector.xcstrings
Mac/Inspector/mul.lproj/NothingInspector.xcstrings
Mac/MainWindow/Sidebar/mul.lproj/SidebarView.xcstrings
Mac/MainWindow/Timeline/mul.lproj/TimelineContainerView.xcstrings
Shared/DefaultAccountNames.xcstrings
Modules/ActivityLog/Sources/ActivityLog/Resources/Localizable.xcstrings'''.splitlines()
PROJECT = 'NetNewsWire.xcodeproj/project.pbxproj'
PRINTF = re.compile(r'%(?:\d+\$)?(?:[-+ #0]*\d*(?:\.\d+)?)?(?:hh|ll|[hljztL])?[@diuoxXfFeEgGaAcCsSp%]')
VARIABLE = re.compile(r'\$\{[^}]+\}')
LINK = re.compile(r'\]\((https?://[^)]+)\)')
UNCHANGED = {'NetNewsWire', 'JavaScript', 'iCloud', 'URL', 'Safari', 'API URL: https://fresh.rss.net/api/greader.php', 'https://fresh.rss.net/api/greader.php', '[netnewswire.com](https://netnewswire.com/)'}

def read_terms():
    out = {}
    for n,line in enumerate(Path(__file__).with_name('translations.tsv').read_text(encoding='utf-8').splitlines(),1):
        if not line: continue
        src,dst = (s.replace(r'\n','\n') for s in line.split('\t',1))
        if src in out and out[src]!=dst: raise ValueError(f'Conflicting translation on line {n}: {src}')
        validate(src,dst)
        out[src]=dst
    return out

def validate(src,dst):
    for regex in (PRINTF, VARIABLE, LINK):
        if collections.Counter(regex.findall(src)) != collections.Counter(regex.findall(dst)):
            raise ValueError(f'Placeholder/link mismatch: {src!r} => {dst!r}')

def translate(src, terms, missing):
    if src in terms: return terms[src]
    if src in UNCHANGED or not src or src.isdecimal(): return src
    missing.add(src)
    return None

def translate_variations(node, terms, missing):
    if 'stringUnit' in node:
        val=translate(node['stringUnit']['value'],terms,missing)
        if val is None: return None
        return {'stringUnit':{'state':'translated','value':val}}
    if 'variations' in node:
        out={}
        for kind,variants in node['variations'].items():
            out[kind]={}
            for name,child in variants.items():
                result=translate_variations(child,terms,missing)
                if result is None: return None
                out[kind][name]=result
        return {'variations':out}
    raise ValueError(f'Unrecognized English localization structure: {node}')

def patch_catalog(obj, terms):
    if obj.get('sourceLanguage')!='en': raise ValueError('Expected an English source catalog')
    missing=set(); translated=0; existing=0; skipped=0
    for key,entry in obj['strings'].items():
        if entry.get('shouldTranslate') is False or entry.get('extractionState')=='stale' or key=='':
            skipped+=1; continue
        loc=entry.get('localizations',{})
        if LANG in loc:
            existing+=1; continue
        if 'en' in loc:
            result=translate_variations(loc['en'],terms,missing)
        else:
            value=translate(key,terms,missing)
            result=None if value is None else {'stringUnit':{'state':'translated','value':value}}
        if result is not None:
            entry.setdefault('localizations',{})[LANG]=result
            translated+=1
    return translated,existing,skipped,missing

def patch_project(src):
    pattern=r'(knownRegions\s*=\s*\()(.*?)(\);)'
    m=re.search(pattern,src,re.S)
    if not m: raise ValueError('Could not find knownRegions in Xcode project')
    if re.search(r'(?<![\w-])"?zh-Hans"?\s*,',m[2]): return src
    inner=m[2]; indent=re.search(r'\n([\t ]+)en,',inner)
    if not indent: raise ValueError('Unknown project formatting')
    last_newline=inner.rfind('\n')
    return src[:m.start(2)]+inner[:last_newline]+f'\n{indent[1]}"zh-Hans",'+inner[last_newline:]+src[m.end(2):]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path,help='Git checkout of NetNewsWire')
    p.add_argument('--apply',action='store_true',help='Write changes to source checkout (default: dry run)')
    p.add_argument('--report',type=Path,help='Write JSON coverage report')
    args=p.parse_args(); root=args.source.resolve(); terms=read_terms()
    def git(*argv): return subprocess.check_output(['git','-C',str(root),*argv],text=True).strip()
    if git('rev-parse','HEAD')!=git('rev-parse',f'{TAG}^{{commit}}'):
        sys.exit(f'Use the exact {TAG} checkout. No changes made.')
    dirty=git('status','--porcelain','--',*FILES,PROJECT)
    if dirty: sys.exit('Target files already have changes; use a clean checkout. No changes made.\n'+dirty)
    changes={}; stats=[]; all_missing=set()
    for rel in FILES:
        path=root/rel
        obj=json.loads(path.read_text(encoding='utf-8'))
        before=copy.deepcopy(obj)
        n,e,s,missing=patch_catalog(obj,terms)
        # All original non-Chinese resources and keys must remain identical.
        check=copy.deepcopy(obj)
        for key,v in check['strings'].items():
            orig=before['strings'][key]
            if LANG not in orig.get('localizations',{}) and LANG in v.get('localizations',{}):
                del v['localizations'][LANG]
                if 'localizations' not in orig: del v['localizations']
        if check!=before: raise ValueError(f'Existing resource was changed: {rel}')
        if obj!=before: changes[path]=json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
        stats.append({'file':rel,'keys':len(obj['strings']),'added':n,'existing':e,'skipped':s,'missing_unique':sorted(missing)})
        all_missing.update(missing)
    project=root/PROJECT; src=project.read_text(encoding='utf-8'); new=patch_project(src)
    if new!=src: changes[project]=new
    report={'tag':TAG,'dictionary_terms':len(terms),'catalogs':stats,'total_keys':sum(x['keys'] for x in stats),'added':sum(x['added'] for x in stats),'existing':sum(x['existing'] for x in stats),'skipped':sum(x['skipped'] for x in stats),'missing_unique':sorted(all_missing)}
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if args.report: args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if args.apply:
        for path,content in changes.items(): path.write_text(content,encoding='utf-8')
        print(f'Updated {len(changes)} source files. Inspect git diff; no application was built or modified.')
    else: print('Dry run only. To write changes, use --apply.')

if __name__=='__main__': main()
