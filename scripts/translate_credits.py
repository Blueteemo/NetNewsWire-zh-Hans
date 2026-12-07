#!/usr/bin/env python3
"""Translate exact 7.3.1 Credits.rtf segments without altering RTF links or names.
Writes a new file only. Use the result on a separately signed test copy.
"""
import argparse
from pathlib import Path
import re

PAIRS = [
 (r'\cf2 Credits', '致谢名单'),
 (r'\cf2 Contributing Developers', '贡献开发者'),
 ('App Icon', '应用图标'),
 ('Feedly Syncing', 'Feedly 同步'),
 ('NewsBlur Syncing', 'NewsBlur 同步'),
 ("Under-the-Hood Magic and CSS Stylin's", '底层技术与 CSS 样式'),
 ('Newsfoot (JS footnote displayer)', 'Newsfoot（JS 脚注显示工具）'),
 (r'\cf2 Help Book', '帮助文档'),
 ('And featuring contributions from', '以及以下贡献者'),
 (r', and {\field', '，以及 '),
 ('many more', '更多贡献者'),
 (r'\cf2 Acknowledgments', '鸣谢'),
 (' (greatest SQLite wrapper ever in history) is by ', '（堪称史上最出色的 SQLite 封装库），由 '),
 (r'{\fldrslt Flying Meat Software}}.', '。'),
 (r'{\fldrslt \cf2 Sparkle}} is by ', ' 由 '),
 ('Sparkle Project.', 'Sparkle 项目。'),
 (r'\cf2 Thanks', '感谢'),
 ('Thanks to Sheila and my family; thanks to my friends in Seattle and around the globe; thanks to the ever-patient and ever-awesome NetNewsWire beta testers. Thanks to ', '感谢 Sheila 和我的家人，感谢我在西雅图及世界各地的朋友，也感谢始终耐心而出色的 NetNewsWire Beta 测试者。感谢 '),
 (r'{\fldrslt GitHub}} and ', ' 和 '),
 (r'{\fldrslt Discourse}} for making open source collaboration easy and fun.', ' 让开源协作变得轻松有趣。'),
 (r'\cf2 Dedication', '献词'),
 ('NetNewsWire 7 is dedicated to everyone working to save democracy in the United States and around the world.', '谨将 NetNewsWire 7 献给所有为捍卫美国及世界各地民主而努力的人们。'),
]

def escape_rtf(s):
    result = []
    for c in s:
        if c in '\\{}': result.append('\\'+c)
        elif ord(c)<128: result.append(c)
        else:
            raw=c.encode('utf-16-le')
            for i in range(0,len(raw),2):
                n=int.from_bytes(raw[i:i+2],'little',signed=True)
                result.append(f'\\u{n}?')
    return ''.join(result)

def translate(data):
    # ASCII control words and literal text are preserved byte-for-byte otherwise.
    s=data.decode('ascii')
    if not s.startswith('{\\rtf1'): raise ValueError('Not an RTF file')
    for old, zh in PAIRS:
        if s.count(old)!=1: raise ValueError(f'Expected exactly one match: {old!r}')
        if old.startswith(r'\cf2 '): new=r'\cf2 '+escape_rtf(zh)
        elif old==r', and {\field': new=escape_rtf(zh)+r'{\field'
        elif old.startswith(r'{\fldrslt '):
            # Preserve the entire field and its linked display name.
            end=old.index('}}')+2
            new=old[:end]+escape_rtf(zh)
        else: new=escape_rtf(zh)
        s=s.replace(old,new,1)
    links=lambda x: re.findall(r'HYPERLINK "[^"]+"',x)
    if links(s)!=links(data.decode('ascii')): raise ValueError('Hyperlink set changed')
    return s.encode('ascii')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    out=translate(args.original.read_bytes())
    with args.output.open('xb') as f:f.write(out)
    print('Translated RTF written; verify rendering and all attribution before use.')
