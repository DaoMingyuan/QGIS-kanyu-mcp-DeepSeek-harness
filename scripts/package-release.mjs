import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'


const root = fileURLToPath(new URL('..', import.meta.url))
const output = join(root, 'releases')
mkdirSync(output, { recursive: true })
const manifest = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'))
const npmCommand = process.platform === 'win32' ? 'npm.cmd' : 'npm'
const tarball = execFileSync(npmCommand, ['pack', '--ignore-scripts', '--pack-destination', output], {
  cwd: root,
  encoding: 'utf8',
  shell: process.platform === 'win32',
}).trim().split(/\r?\n/).at(-1).trim()
const zipName = `QGISMCP-${manifest.version}.zip`
const zipCode = `
import os, pathlib, zipfile
root = pathlib.Path(os.environ['root_directory'])
source = root / 'qgis_plugin' / 'QGISMCP'
target = root / 'releases' / os.environ['zip_name']
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(source.rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
            archive.write(path, pathlib.Path('QGISMCP') / path.relative_to(source))
print(target)
`
const pythonCommand = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3')
execFileSync(pythonCommand, ['-c', zipCode], {
  cwd: root,
  env: { ...process.env, root_directory: root, zip_name: zipName },
  stdio: 'inherit',
})
const checksums = [tarball, zipName].map(name => {
  const digest = createHash('sha256').update(readFileSync(join(output, name))).digest('hex')
  return `${digest}  ${name}`
})
writeFileSync(join(output, 'SHA256SUMS.txt'), `${checksums.join('\n')}\n`)
console.log(`Release artifacts: ${tarball}, ${zipName}`)
