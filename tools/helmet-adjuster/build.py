"""把剪影数据、默认钢盔和（可选）参考照片填进 template.html，生成单文件页面。
用法：python build.py <bodies.json> <helmets.json> <输出.html> [refs.json]
参考照片是用户自己的素材，不进公开仓库。"""
import sys, json, os
b, h, out = sys.argv[1:4]
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'template.html'), encoding='utf-8').read()
j = lambda f: json.dumps(json.load(open(f, encoding='utf-8')), separators=(',', ':'))
s = s.replace('/*BODY*/', j(b)).replace('/*DEF*/', j(h)).replace('/*REF*/', j(sys.argv[4]) if len(sys.argv) > 4 else '{}')
open(out, 'w', encoding='utf-8').write(s); print(out, len(s) // 1024, 'KB')
