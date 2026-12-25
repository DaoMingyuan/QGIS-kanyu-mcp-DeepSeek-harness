import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { test } from 'node:test'
import YAML from 'yaml'
import { dshYamlOptions } from '../scripts/dsh-yaml.mjs'


const manifest = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8'))

function rows() {
  const patch = YAML.parse(readFileSync(new URL('../cordis.patch.yml', import.meta.url), 'utf8'), dshYamlOptions)
  return patch.flatMap(entry => entry.insert || [])
}

test('bundle declares a QGIS conversation preset and public skill', () => {
  const preset = rows().find(row => row.id === 'preset-qgis-kanyu')
  assert.ok(preset)
  assert.equal(preset.name, '@deepseek-ai/dsh-agent-preset')
  assert.equal(preset.config.id, 'qgis-kanyu')
  assert.equal(preset.config.name, 'QGIS 堪舆')
  const skill = preset.config.plugins.find(row => row.id === 'skill-filesystem')
  assert.ok(skill)
  assert.match(skill.config.customSkillDirs[0], /qgis-kanyu-mcp-deepseek-harness/)
  assert.ok(existsSync(new URL('../skills/qgis-plugin-builder/SKILL.md', import.meta.url)))
  assert.equal(preset.config.plugins.some(row => row.name === '@deepseek-ai/dsh-progress-updates'), false)
  const persona = preset.config.plugins.find(row => row.id === 'persona')
  assert.match(persona.config.prefix, /QGISMCP/)
  assert.match(persona.config.prefix, /read-only|只读/)
})

test('QGISMCP uses bounded loopback Streamable HTTP with reconnect and on-demand tools', () => {
  const mcp = rows().find(row => row.id === 'mcp-qgis-kanyu')
  assert.ok(mcp)
  assert.equal(mcp.name, '@deepseek-ai/dsh-mcp-client')
  assert.equal(mcp.config.serverName, 'QGISMCP')
  assert.match(mcp.config.serverName, /^[A-Za-z0-9_-]{1,32}$/)
  assert.equal(mcp.config.transport, 'streamable-http')
  assert.equal(mcp.config.url, 'http://127.0.0.1:18765/mcp')
  assert.equal(mcp.config.failOnStartupError, false)
  assert.equal(mcp.config.startupTimeoutMs, 5000)
  assert.equal(mcp.config.toolCallTimeoutMs, 120000)
  assert.equal(mcp.config.toolLoading, 'on-demand')
  assert.equal(mcp.config.reconnect.enabled, true)
  assert.equal(mcp.config.reconnect.maxAttempts, 120)
})

test('bundle has no install-time scripts and supports tested DSH versions', () => {
  assert.equal(manifest.dsh.bundle.patch, './cordis.patch.yml')
  assert.equal(manifest.scripts.install, undefined)
  assert.equal(manifest.scripts.prepare, undefined)
  assert.equal(manifest.scripts.postinstall, undefined)
  assert.equal(manifest.engines.dsh, '>=0.3.0-rc.4 <0.5.0')
})

test('standalone config checker validates the actual patch', () => {
  const output = execFileSync(process.execPath, ['scripts/check-config.mjs'], {
    cwd: new URL('..', import.meta.url),
    encoding: 'utf8',
  })
  assert.match(output, /qgis-kanyu, QGISMCP/)
})
