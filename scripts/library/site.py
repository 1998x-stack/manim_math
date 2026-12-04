"""Build a static library and the compatible gallery from validated authority."""
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
from string import Template
from urllib.parse import quote, unquote, urlsplit
from .gallery import catalog_bytes
from .generated import replace_generated
from .publications import load_publications
from .storage import encoded, read_json, safe_path


def source_url(path):
    return 'https://github.com/1998x-stack/manim_math/blob/main/' + quote(path, safe='/')


def _page(template, title, body, prefix):
    return template.substitute(title=escape(title), body=body, prefix=prefix).encode()


def site_outputs(repository):
    root = repository.root
    template = Template((root / 'site/page.html').read_text(encoding='utf-8'))
    taxonomy = read_json(root / 'data/taxonomy.json')
    publications = load_publications(root)
    live = {}
    outputs = {'site/library.css': (root / 'site/library.css').read_bytes(),
               'site/library.js': (root / 'site/library.js').read_bytes(),
               'catalog.json': catalog_bytes(root, repository.topics)}
    for _, pub in publications:
        if pub['status'] == 'published':
            live.setdefault(pub['topic_id'], []).append(pub)
            for artifact in pub['artifacts']:
                outputs[artifact['path']] = safe_path(root, artifact['path'])
    summary = repository.summary()
    outputs['library/summary.json'] = encoded(summary)
    cards = []
    scenes = {s['id']: s for s in repository.scenes}
    artifacts = {a['id']: a for a in repository.artifacts}
    for topic in sorted(repository.topics, key=lambda t: (t['stage'], t['track'], t['id'])):
        key = topic['id']
        title = escape(topic['title'])
        stage = escape(taxonomy['stages'][topic['stage']])
        domain = escape(taxonomy['domains'][topic['domain']])
        track = escape(topic['curriculum'].get('grade_label') or {'olympiad': '奥数专题', 'a-level': 'A-Level', 'exploration': '独立专题', 'legacy': '历史待归类'}.get(topic['track'], topic['track']))
        variants = live.get(key, [])
        status = f'{len(variants)} 个已审核版本' if variants else '待制作 / 待审核'
        search = escape(' '.join([key, topic['title'], topic['description'] or '']).lower(), quote=True)
        cards.append(f'<article class="topic-card" data-stage="{topic["stage"]}" data-domain="{topic["domain"]}" data-search="{search}"><div class="id">{key}</div><h2><a href="../topics/{key}/index.html">{title}</a></h2><p class="meta">{stage} · {track} · {domain}</p><span class="pill">{status}</span></article>')
        description = escape(topic['description']) if topic['description'] else '尚无经整理的知识点描述。'
        math_status = {'not_reviewed': '待审核', 'reviewing': '审核中', 'reviewed': '已审核'}[topic['math_review_status']]
        classification = '候选分类' if topic['classification_status'] == 'proposed' else '已审核分类'
        body = f'<p class="eyebrow">{stage} / {track} / {domain}</p><h1>{title}</h1><p class="id">{key}</p><section class="content"><h2>知识点说明</h2><p class="description">{description}</p><p class="meta">数学审核：{math_status}；分类：{classification}</p></section>'
        body += '<section class="content"><h2>视频版本</h2>'
        if not variants:
            body += '<p class="empty">暂无已审核视频版本。</p>'
        for pub in variants:
            final = next(a for a in pub['artifacts'] if a['role'] == 'final')
            media = '../../' + quote(final['path'], safe='/')
            body += f'<h3>{escape(pub["language"])} · {escape(pub["platform"])}</h3><video controls preload="none" src="{media}"></video><p><a href="{media}" download>下载此版本视频</a></p>'
        body += '</section><section class="content"><h2>源码与历史资料</h2><p class="meta">以下 Scene 为候选关联；历史媒体尚未按新作品标准审核。</p><ul>'
        for scene_id in topic['scene_ids']:
            scene = scenes[scene_id]
            body += f'<li><a href="{source_url(scene["source"])}">{escape(scene["class"])}</a> · {scene_id} · 候选</li>'
        for artifact_id in topic['artifact_ids']:
            artifact = artifacts[artifact_id]
            body += f'<li><a href="{source_url(artifact["path"])}">{escape(Path(artifact["path"]).name)}</a> · 历史引用，权利状态待核实</li>'
        body += '</ul></section><section class="content"><h2>来源</h2>'
        source = topic['source']
        url = 'https://github.com/' + quote(source['repository'], safe='/') + '/blob/' + source['commit'] + '/' + quote(source['path'], safe='/')
        body += f'<p><a href="{url}">查看固定版本来源</a></p><p class="id">{source["commit"]}</p></section>'
        outputs[f'topics/{key}/index.html'] = _page(template, topic['title'], body, '../..')
    stage_options = ''.join(f'<option value="{escape(k)}">{escape(v)}</option>' for k, v in taxonomy['stages'].items())
    domain_options = ''.join(f'<option value="{escape(k)}">{escape(v)}</option>' for k, v in taxonomy['domains'].items())
    body = '<p class="eyebrow">数学知识 / 动画作品 / 审核记录</p><h1>每个知识点，一个可追溯的起点。</h1><p>按学段或数学领域寻找知识点，查看已有源码、历史资料和独立审核的视频版本。</p>'
    body += f'<div class="stats"><span><strong>{summary["topics"]}</strong>知识点</span><span><strong>{summary["published_topics"]}</strong>已有审核视频</span><span><strong>{summary["published_variants"]}</strong>已审核版本</span></div>'
    body += f'<div class="filters"><label>搜索标题、描述或 ID<input id="search" type="search" autocomplete="off"></label><label>学段<select id="stage"><option value="">全部学段</option>{stage_options}</select></label><label>数学领域<select id="domain"><option value="">全部领域</option>{domain_options}</select></label></div><p id="result-count" class="results" role="status" aria-live="polite">共 {len(cards)} 个知识点</p><p id="no-results" class="empty" hidden>未找到匹配知识点，请调整搜索词或筛选条件。</p><div class="grid">' + ''.join(cards) + '</div>'
    outputs['library/index.html'] = _page(template, '知识库', body, '..')
    gallery = (root / 'assets/index.html').read_text(encoding='utf-8')
    outputs['index.html'] = gallery.encode()
    outputs['404.html'] = _page(template, '页面未找到', '<h1>页面未找到</h1><p>请从知识库重新选择知识点。</p>', '.')
    return outputs


class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {'href', 'src'} and value:
                self.links.append(value)


def validate_links(outputs):
    errors = []
    for name, payload in outputs.items():
        if not name.endswith('.html') or not isinstance(payload, bytes):
            continue
        parser = _Links()
        parser.feed(payload.decode())
        for value in parser.links:
            url = urlsplit(value)
            if url.scheme or url.netloc or not url.path:
                continue
            # Root-relative URLs would break project Pages deployments.
            if url.path.startswith('/'):
                errors.append(f'{name}: root-relative link {value}')
                continue
            import posixpath
            target = posixpath.normpath(posixpath.join(str(Path(name).parent), unquote(url.path)))
            if target.endswith('/') or not Path(target).suffix:
                target = target.rstrip('/') + '/index.html'
            if target not in outputs:
                errors.append(f'{name}: missing internal link {value}')
    return errors


def build_site(repository, destination):
    repository.require_valid(check_gallery=False)
    destination = Path(destination).absolute()
    root = repository.root.resolve()
    resolved = destination.resolve()
    if resolved == root or root.is_relative_to(resolved):
        raise ValueError('build destination cannot contain repository sources')
    if resolved.is_relative_to(root) and resolved.relative_to(root).parts[0] not in {'_site', '.build'}:
        raise ValueError('in-repository build destination must be under _site or .build')
    outputs = site_outputs(repository)
    errors = validate_links(outputs)
    if errors:
        raise ValueError('\n'.join(errors))
    replace_generated(destination, outputs)
    return {'destination': str(destination), 'files': len(outputs), **repository.summary()}
