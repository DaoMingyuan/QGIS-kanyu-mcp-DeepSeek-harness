import { spawnSync } from 'node:child_process'


export function detectDsh(env = process.env) {
  if (env.DSH_CLI) return env.DSH_CLI
  const lookup = process.platform === 'win32' ? 'where.exe' : 'which'
  const result = spawnSync(lookup, ['dsh'], { encoding: 'utf8' })
  return result.status === 0 && result.stdout.trim() ? 'dsh' : 'npm'
}
