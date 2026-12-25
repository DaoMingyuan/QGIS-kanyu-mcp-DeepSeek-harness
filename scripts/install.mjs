import { spawnSync } from 'node:child_process'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { detectDsh } from './detect-dsh.mjs'


const bundleDirectory = fileURLToPath(new URL('..', import.meta.url))

export function installDsh({
  profile = 'web',
  bundleDir = bundleDirectory,
  command = detectDsh(),
  dshVersion = '0.4.0-alpha.1',
  env = process.env,
  runner = null,
} = {}) {
  if (profile === 'desktop') {
    throw new Error('desktop profile 只能由 Electron 管理；请在 DeepSeek Harness Desktop 的插件管理界面选择此仓库。 / Use the Electron plugin manager.')
  }
  const executable = process.platform === 'win32' && ['npm', 'dsh'].includes(command) ? `${command}.cmd` : command
  const execute = runner || (args => spawnSync(executable, args, { cwd: bundleDir, env, encoding: 'utf8', shell: process.platform === 'win32' }))
  const prefix = command === 'npm'
    ? ['exec', '--yes', '--package=node@24.22.3', `--package=@deepseek-ai/dsh@${dshVersion}`, '--', 'dsh']
    : []
  const added = execute([...prefix, 'plugin', '--profile', profile, 'add', bundleDir])
  if (added.status !== 0) {
    throw new Error(`DSH plugin installation failed: ${added.stderr || added.stdout}`)
  }
  const dumped = execute([...prefix, '--profile', profile, '--dump-config'])
  if (dumped.status !== 0) {
    throw new Error(`DSH config validation failed: ${dumped.stderr || dumped.stdout}`)
  }
  const config = `${dumped.stdout || ''}${dumped.stderr || ''}`
  for (const marker of ['preset-qgis-kanyu', 'mcp-qgis-kanyu', 'QGISMCP']) {
    if (!config.includes(marker)) throw new Error(`DSH config is missing ${marker}`)
  }
  return { profile, bundleDir, config, endpoint: 'http://127.0.0.1:18765/mcp' }
}

function main() {
  const profileIndex = process.argv.indexOf('--profile')
  const profile = profileIndex >= 0 ? process.argv[profileIndex + 1] : 'web'
  const result = installDsh({ profile })
  console.log(JSON.stringify({ profile: result.profile, endpoint: result.endpoint, bundleDir: result.bundleDir }, null, 2))
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main()
}
