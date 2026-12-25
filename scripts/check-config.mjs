import { readFileSync } from 'node:fs'
import YAML from 'yaml'
import { dshYamlOptions } from './dsh-yaml.mjs'


const patch = YAML.parse(readFileSync(new URL('../cordis.patch.yml', import.meta.url), 'utf8'), dshYamlOptions)
const rows = patch.flatMap(entry => entry.insert || [])
const preset = rows.find(row => row.id === 'preset-qgis-kanyu')
const mcp = rows.find(row => row.id === 'mcp-qgis-kanyu')

if (preset?.name !== '@deepseek-ai/dsh-agent-preset' || preset.config?.id !== 'qgis-kanyu') {
  throw new Error('Invalid qgis-kanyu agent preset')
}
if (mcp?.name !== '@deepseek-ai/dsh-mcp-client' || mcp.config?.serverName !== 'QGISMCP') {
  throw new Error('Invalid QGISMCP registration')
}
if (mcp.config.transport !== 'streamable-http' || mcp.config.url !== 'http://127.0.0.1:18765/mcp') {
  throw new Error('QGISMCP must use the loopback Streamable HTTP endpoint')
}
if (mcp.config.failOnStartupError !== false || mcp.config.toolLoading !== 'on-demand') {
  throw new Error('QGISMCP must allow offline startup and on-demand tool loading')
}

console.log('DSH config OK: qgis-kanyu, QGISMCP')
