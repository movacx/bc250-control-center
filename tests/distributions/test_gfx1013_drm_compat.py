"""Run with unittest as well as pytest; all source edits stay in a temp tree."""
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/system/bc250-gfx1013-source.sh'
FUNCTION = SCRIPT.read_text().split('adapt_drm_exec() {', 1)[1].split('\nprepare_meson()', 1)[0]
FUNCTION = 'adapt_drm_exec() {' + FUNCTION


class DrmCompatibilityTest(unittest.TestCase):
    def run_adaptation(self, arity, layout="flat"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            build = root
            common = root
            if layout != "flat":
                build = root / 'modules/kernel/build'
                common = root / 'linux-headers-common'
                build.mkdir(parents=True)
                if layout == "source-link":
                    (build.parent / 'source').symlink_to(common)
                else:
                    (build / 'Makefile').write_text(f'include {common}/Makefile\n')
            header = common / 'include/drm/drm_exec.h'
            header.parent.mkdir(parents=True)
            args = {2: 'exec, obj', 3: 'exec, index, obj', 4: 'a, b, c, d'}[arity]
            header.write_text(''.join(
                f'#define {name}({args}) body\n' for name in (
                    'drm_exec_for_each_locked_object',
                    'drm_exec_for_each_locked_object_reverse',
                )
            ))
            source = root / 'driver.c'
            original = ('drm_exec_for_each_locked_object(&p->exec, index, obj) { use(obj); }\n'
                        'drm_exec_for_each_locked_object_reverse(exec, i, bo) { use(bo); }\n')
            source.write_text(original)
            result = subprocess.run(
                ['bash', '-c', FUNCTION + '\nadapt_drm_exec "$1" "$2"', 'test', str(build), str(root)],
                capture_output=True, text=True, check=False,
            )
            return result, source.read_text(), original

    def test_two_argument_headers(self):
        result, changed, _ = self.run_adaptation(2)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('(&p->exec, obj) { use(obj); }', changed)
        self.assertIn('(exec, bo) { use(bo); }', changed)

    def test_three_argument_headers(self):
        result, changed, original = self.run_adaptation(3)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(changed, original)

    def test_debian_split_headers_via_source_link(self):
        result, changed, _ = self.run_adaptation(2, "source-link")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('(&p->exec, obj) { use(obj); }', changed)

    def test_debian_split_headers_via_build_makefile(self):
        result, changed, _ = self.run_adaptation(2, "makefile")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('(&p->exec, obj) { use(obj); }', changed)

    def test_unknown_signature_is_rejected(self):
        result, changed, original = self.run_adaptation(4)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Unsupported DRM iterator signature', result.stderr)
        self.assertEqual(changed, original)


if __name__ == '__main__':
    unittest.main()


def test_linux_618_gfxoff_guard_keeps_its_original_gfx11_condition(tmp_path):
    tree = tmp_path / 'tree'
    target = tree / 'drivers/gpu/drm/amd/amdgpu/amdgpu_amdkfd.c'
    target.parent.mkdir(parents=True)
    fixture = SCRIPT.parents[2] / 'tests/fixtures/gfx1013/linux-6.18.65-compute-idle.c'
    target.write_bytes(fixture.read_bytes())
    function = SCRIPT.read_text().split('apply_compute_gfxoff_618() {', 1)[1].split('\nadapt_drm_exec()', 1)[0]
    function = 'apply_compute_gfxoff_618() {' + function
    result = subprocess.run(['bash', '-c', function + '\napply_compute_gfxoff_618 "$1"', 'compat', str(tree)],
                            text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    changed = target.read_text()
    assert 'bool bc250 = adev->pdev->device == 0x13FE;' in changed
    assert 'AMDGPU_MES_VERSION_MASK) <= 64)) || bc250)' in changed
    assert 'GFX1013 COMPUTE_GFXOFF_GUARD' in changed
    assert '== 12' not in changed
    # A changed predicate must fail without editing any source.
    target.write_text(fixture.read_text().replace('<= 64', '<= 99'))
    original = target.read_bytes()
    result = subprocess.run(['bash', '-c', function + '\napply_compute_gfxoff_618 "$1"', 'compat', str(tree)],
                            text=True, capture_output=True)
    assert result.returncode != 0
    assert target.read_bytes() == original
