#!/usr/bin/env python3
"""페이지에 쓰인 글자만 남긴 글꼴 만들기. 사용법: python3 build/fonts.py <Pretendard woff2 폴더> <Gowun Batang 700 파일들이 있는 폴더>
필요: pip install fonttools brotli. 없는 글자는 기기 글꼴로 보인다."""
import glob, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); pre, gow = sys.argv[1:3]
t = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(R + '/*.html') + glob.glob(R + '/e/*.html') + glob.glob(R + '/assets/*.js'))
f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8'); f.write(''.join(sorted(set(t) | set(map(chr, range(32, 127)))))); f.close()
for src, out in ((pre + '/Pretendard-Regular.woff2', 'pre-400'), (pre + '/Pretendard-Bold.woff2', 'pre-700'), (gow, 'gowun-700')):
    subprocess.run([sys.executable, '-m', 'fontTools.subset', src, '--text-file=' + f.name, '--flavor=woff2', '--output-file=%s/assets/fonts/%s.woff2' % (R, out)], check=True); print(out, os.path.getsize('%s/assets/fonts/%s.woff2' % (R, out)) // 1024, 'KB')
