#!/usr/bin/env python3
"""Package TouchCanvas as the host's plugin ZIP and load it like the App does.

    python tools/selftest_touchcanvas_host.py /path/to/mipad-dp-touch
    python tools/selftest_touchcanvas_host.py --package dist/touchcanvas-plugin-0.1.2.zip

Uses a temporary DPTOUCH_PLUGINS_DIR: never touches the user's installed plugins.
"""
import argparse
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]

failures = []


def check(name, condition, detail=''):
    if not condition:
        failures.append(name)
        print('  ✗ %s%s' % (name, (' — ' + detail) if detail else ''))


def build_zip(target):
    target.parent.mkdir(parents=True, exist_ok=True)
    files = [SRC / name for name in ('plugin.json', 'README.md', 'LICENSE')]
    files.extend(sorted((SRC / 'touchcanvas_plugin').glob('*.py')))
    with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(SRC).as_posix(), (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', type=Path, nargs='?', help='Mipad DP Touch source checkout')
    parser.add_argument('--package', type=Path, help='Build a local plugin ZIP without running the host test')
    args = parser.parse_args()
    if args.package is not None:
        if args.host is not None:
            parser.error('choose either --package or a host checkout')
        print(build_zip(args.package))
        return 0
    if args.host is None or not (args.host / 'src' / 'dptouch_plugin.py').is_file():
        parser.error('provide the Mipad DP Touch source checkout')
    sys.path.insert(0, str(args.host.resolve() / 'src'))
    import dptouch_plugin as PLUG

    host_version = '2.3.0'
    with tempfile.TemporaryDirectory() as folder:
        os.environ['DPTOUCH_PLUGINS_DIR'] = folder
        package = build_zip(Path(folder) / 'touchcanvas.zip')
        names = zipfile.ZipFile(package).namelist()
        check('清单在包里', 'plugin.json' in names)
        check('入口模块在包里', 'touchcanvas_plugin/__init__.py' in names)
        check('开发自检不随包发布', 'selftest.py' not in names)

        rec = PLUG.install_from_zip(package, 'local', host_version, pid='touchcanvas')
        manifest = json.loads((SRC / 'plugin.json').read_text(encoding='utf-8'))
        check('宿主安装成功', rec.get('version') == manifest['version'], json.dumps(rec, ensure_ascii=False))
        check('宿主能发现插件', PLUG.plugin_ids().count('touchcanvas') == 1)
        data = Path(PLUG.plugin_root('touchcanvas')) / 'data'
        data.mkdir(exist_ok=True)
        sentinel = data / 'upgrade-sentinel'
        sentinel.write_bytes(b'existing notes')
        PLUG.install_from_zip(package, 'local', host_version, pid='touchcanvas')
        check('重装保留插件数据', sentinel.exists() and sentinel.read_bytes() == b'existing notes')
        meta = PLUG.get('touchcanvas')
        raw = json.loads((Path(PLUG.plugin_root('touchcanvas')) / rec['version'] /
                          'plugin.json').read_text(encoding='utf-8'))
        check('清单字段完整', raw['name'] == 'TouchCanvas' and meta['entry'] == raw['entry'] and raw['api'] == 1
              and raw['min_host'] == '2.2.7')

        module = PLUG.load('touchcanvas')
        check('入口导入', getattr(module, 'VERSION', None) == manifest['version'])
        controller = module.create(log=lambda message: None)
        check('create 返回控制器', hasattr(controller, 'toggle') and hasattr(controller, 'close'))
        check('数据目录独立', 'touchcanvas' in str(controller.root))
        controller.build()
        check('窗口标题', 'TouchCanvas' in controller.win.title())
        controller.close()
        print('  ✓ 打包、安装、发现、加载、建窗')

    for leftover in ('DPTOUCH_PLUGINS_DIR',):
        os.environ.pop(leftover, None)
    print('\n失败 %d' % len(failures))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
