"""Command orchestration; domain modules perform no argument parsing."""
import argparse
import json
from pathlib import Path
from .gallery import catalog_bytes
from .generated import check_generated, replace_generated
from .repository import Repository
from .scaffold import scaffold
from .storage import atomic_write, encoded, variant_dir
from .views import views


def parser(default_root):
    result = argparse.ArgumentParser(description='Math video library: authority, review and reproducible delivery')
    result.add_argument('--root', type=Path, default=default_root)
    commands = result.add_subparsers(dest='command', required=True)
    check = commands.add_parser('check', help='validate all data and delivery contracts')
    check.add_argument('--json', action='store_true')
    commands.add_parser('summary', help='report actual records and publication state')
    inspect = commands.add_parser('inspect', help='resolve one stable ID to its sources and media')
    inspect.add_argument('topic_id')
    commands.add_parser('views', help='transactionally rebuild owned derived views')
    catalog = commands.add_parser('catalog', help='preview or write the compatible gallery')
    catalog.add_argument('--write', action='store_true')
    build = commands.add_parser('build', help='validate and build the static site')
    build.add_argument('--out', type=Path)
    draft = commands.add_parser('scaffold', help='preview or create one selected draft')
    draft.add_argument('topic_id')
    draft.add_argument('--language', choices=['zh-CN', 'en'], default='zh-CN')
    draft.add_argument('--platform', choices=['douyin', 'xiaohongshu', 'wechat'], default='douyin')
    draft.add_argument('--write', action='store_true')
    migration = commands.add_parser('migrate-v2', help='one-time normalization; refuses mixed/repeated migration')
    migration.add_argument('--write', action='store_true')
    return result


def main(default_root, argv=None):
    args = parser(default_root).parse_args(argv)
    root = args.root.resolve()
    if args.command == 'migrate-v2':
        from .migrate_v2 import migrate
        print(json.dumps(migrate(root, args.write), ensure_ascii=False, indent=2))
        return 0
    try:
        repository = Repository.open(root)
    except (ValueError, OSError) as exc:
        if args.command == 'check' and args.json:
            print(json.dumps({'valid': False, 'issues': [str(exc)]}, ensure_ascii=False, indent=2))
            return 1
        raise
    if args.command == 'check':
        errors = repository.check()
        if not errors:
            errors.extend(check_generated(root / 'data/views', views(repository.topics)))
        if args.json:
            print(json.dumps({'valid': not errors, 'issues': errors}, ensure_ascii=False, indent=2))
        elif errors:
            raise ValueError('\n'.join(errors))
        else:
            print(f'{len(repository.topics)} topics, {len(repository.scenes)} scenes, {len(repository.artifacts)} artifacts: all structural contracts passed; mathematical and visual judgments remain independent.')
        return 1 if errors else 0
    if args.command == 'summary':
        repository.require_valid(check_views=False, check_gallery=False)
        print(json.dumps(repository.summary(), ensure_ascii=False, indent=2))
    elif args.command == 'inspect':
        topic = repository.topic(args.topic_id)
        print(json.dumps({'topic': topic, 'video_directory': variant_dir(topic).as_posix(),
                          'scenes': [s for s in repository.scenes if s['id'] in topic['scene_ids']],
                          'artifacts': [a for a in repository.artifacts if a['id'] in topic['artifact_ids']]},
                         ensure_ascii=False, indent=2))
    elif args.command == 'views':
        repository.require_valid(check_views=False, check_gallery=False)
        replace_generated(root / 'data/views', views(repository.topics))
        print('Derived views rebuilt transactionally; obsolete owned views removed.')
    elif args.command == 'catalog':
        repository.require_valid(check_gallery=False)
        raw = catalog_bytes(root, repository.topics)
        if args.write:
            atomic_write(root / 'assets/catalog.json', raw)
        print(json.dumps({'write': args.write, 'bytes': len(raw), 'path': 'assets/catalog.json'}))
    elif args.command == 'build':
        from .site import build_site
        print(json.dumps(build_site(repository, args.out or root / '_site'), ensure_ascii=False, indent=2))
    else:
        from .topics import validate
        errors = validate(root, repository.topics, check_views=False)
        if errors:
            raise ValueError('\n'.join(errors))
        print(scaffold(root, repository.topic(args.topic_id), args.language, args.platform, args.write).as_posix())
    return 0
