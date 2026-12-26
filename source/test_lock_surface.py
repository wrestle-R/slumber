"""Load the installed lock design with no session lock or authentication requests."""
import json, shutil, subprocess, tempfile
from pathlib import Path

base = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    shell = Path(temp)/'ii'
    shutil.copytree(Path.home()/'.config/quickshell/ii',shell)
    target = shell/'modules/ii/lock'
    entry = next(x for x in json.loads((base/'integration.json').read_text()) if x['path'].endswith('/LockSurface.qml'))
    (target/'LockSurface.qml').write_text(entry['after'])
    shutil.copy(base/'LockNotifications.qml',target)
    dirs = shell/'modules/common/Directories.qml'
    dirs.write_text(dirs.read_text().split('// Cleanup on init')[0]+'}\n')
    (shell/'shell.qml').write_text('''//@ pragma UseQApplication
import QtQuick
import Quickshell
import qs.modules.common
import qs.modules.common.panels.lock
import qs.modules.ii.lock
ShellRoot {
    Component.onCompleted: Config.blockWrites = true
    LockContext { id: testContext }
    LockSurface { id: surface; width: 1920; height: 1200; context: testContext }
    Timer {
        interval: 1200; running: true
        onTriggered: {
            if (Config.options.lock.useHyprlock || !surface.children.length) throw Error("wrong lock");
            console.log("NATIVE_SURFACE_OK");
            Qt.quit();
        }
    }
}''')
    r=subprocess.run(['qs','-p',str(shell)],text=True,capture_output=True,timeout=14)
    logs=r.stdout+r.stderr
    errors=[line for line in logs.splitlines() if 'Error:' in line or 'ERROR' in line]
    assert 'NATIVE_SURFACE_OK' in logs and not errors, errors or logs[-1000:]
    print('Native lock surface loaded with the configured theme.')
