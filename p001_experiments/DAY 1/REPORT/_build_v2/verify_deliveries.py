from pathlib import Path
import hashlib
import json
import re
import zipfile

REPORT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'P001_实验闭环与稳健性评估_v2.pptx': ('_v2_technical', 47),
    'P001_简易汇报_v2.pptx': ('_v2_simple', 30),
    'P001_EXP00-15_SYNTHESIS_图集.pptx': ('_figure_atlas', 129),
}
results = {}
for name, (source_dir, pages) in EXPECTED.items():
    target = REPORT / name
    source = REPORT / source_dir / name
    assert target.is_file() and source.is_file()
    assert hashlib.sha256(target.read_bytes()).digest() == hashlib.sha256(source.read_bytes()).digest()
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        slide_parts = [n for n in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)]
        assert len(slide_parts) == pages, (name, len(slide_parts), pages)
        text = ''.join(
            archive.read(part).decode('utf-8', errors='ignore')
            for part in slide_parts
        )
        assert 'EXP-08 轻量调参尚未展开' not in text
        assert '任务 3 选 Huber，但未收敛' not in text
        media = [n for n in archive.namelist() if n.startswith('ppt/media/')]
        results[name] = {'pages': len(slide_parts), 'media_parts': len(media), 'bytes': target.stat().st_size}

manifest = json.loads((REPORT / '_build_v2' / 'figure_atlas_manifest.json').read_text(encoding='utf-8'))
assert len(manifest) == 128
assert len({row['figure'] for row in manifest}) == 128
assert all(row['caption'].strip() for row in manifest)
results['atlas_manifest'] = {'figures': len(manifest), 'unique_figures': 128, 'captions_nonempty': True}
print(json.dumps(results, ensure_ascii=False, indent=2))
