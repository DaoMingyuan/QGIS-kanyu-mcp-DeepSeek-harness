import assert from 'node:assert/strict'
import { spawn, spawnSync } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { test } from 'node:test'
import { installDsh } from '../scripts/install.mjs'


const enabled = process.env.QGIS_E2E === '1'
const root = fileURLToPath(new URL('..', import.meta.url))

function killTree(child) {
  if (child?.pid) spawnSync('taskkill.exe', ['/PID', String(child.pid), '/T', '/F'], { stdio: 'ignore' })
}

async function waitHealth(url, timeoutMs = 30000) {
  const started = Date.now()
  let lastError
  while (Date.now() - started < timeoutMs) {
    try {
      const response = await fetch(url)
      if (response.ok) return await response.json()
      lastError = new Error(`HTTP ${response.status}`)
    } catch (error) {
      lastError = error
    }
    await new Promise(resolve => setTimeout(resolve, 250))
  }
  throw lastError || new Error(`Timed out: ${url}`)
}

async function waitForLaunchUrl(getLogs, timeoutMs = 90000) {
  const started = Date.now()
  while (Date.now() - started < timeoutMs) {
    const match = /dsh web: (http:\/\/[^\s]+)/.exec(getLogs())
    if (match) return match[1]
    await new Promise(resolve => setTimeout(resolve, 250))
  }
  throw new Error(`DSH web did not become ready: ${getLogs().replace(/([?&]token=)[^\s)]+/g, '$1<redacted>')}`)
}

test('DSH starts offline and reconnects when QGISMCP becomes available', { skip: !enabled, timeout: 180000 }, async () => {
  const home = mkdtempSync(join(tmpdir(), 'qgis-dsh-e2e-'))
  let qgis
  let dsh
  try {
    installDsh({ profile: 'web', command: 'npm', env: { ...process.env, DSH_HOME: home } })
    const npmCommand = process.platform === 'win32' ? 'npm.cmd' : 'npm'
    dsh = spawn(npmCommand, ['exec', '--yes', '--package=node@24.22.3', '--package=@deepseek-ai/dsh@0.4.0-alpha.1', '--', 'dsh', 'web', '--no-open', '--port', '0'], {
      cwd: root,
      env: { ...process.env, DSH_HOME: home },
      shell: process.platform === 'win32',
      stdio: ['ignore', 'pipe', 'pipe'],
    })
    let logs = ''
    dsh.stdout.on('data', chunk => { logs += chunk.toString() })
    dsh.stderr.on('data', chunk => { logs += chunk.toString() })
    const launchUrl = await waitForLaunchUrl(() => logs)
    const exchange = await fetch(launchUrl, { redirect: 'manual' })
    assert.equal(exchange.status, 303)
    const cookie = exchange.headers.get('set-cookie')?.split(';', 1)[0]
    assert.ok(cookie)
    const homeResponse = await fetch(new URL(launchUrl).origin, { headers: { cookie } })
    assert.equal(homeResponse.status, 200)
    assert.equal(new URL(launchUrl).hostname, '127.0.0.1')
    qgis = spawn('powershell.exe', ['-NoProfile', '-Command', '& "C:\\Program Files\\QGIS 4.4.0\\bin\\python-qgis.bat" -u tests/qgis_mcp_service.py'], {
      cwd: root,
      env: { ...process.env, PYTHONUNBUFFERED: '1' },
      stdio: ['ignore', 'pipe', 'pipe'],
    })
    const health = await waitHealth('http://127.0.0.1:18765/health')
    assert.equal(health.service, 'QGISMCP')
    assert.equal(health.tool_count, 65)
    let connectedHealth
    for (let attempt = 0; attempt < 40; attempt++) {
      connectedHealth = await waitHealth('http://127.0.0.1:18765/health')
      if (connectedHealth.recent_methods.includes('initialize') && connectedHealth.recent_methods.includes('tools/list')) break
      await new Promise(resolve => setTimeout(resolve, 250))
    }
    assert.ok(connectedHealth.recent_methods.includes('initialize'))
    assert.ok(connectedHealth.recent_methods.includes('tools/list'))

    const response = await fetch('http://127.0.0.1:18765/mcp', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name: 'get_project_info', arguments: {} } }),
    })
    const result = await response.json()
    assert.equal(result.result.isError, false)
    assert.ok(Object.hasOwn(result.result.structuredContent, 'crs'))
    console.log('Real QGISMCP and DSH web startup: OK')
  } finally {
    killTree(dsh)
    killTree(qgis)
    rmSync(home, { recursive: true, force: true })
  }
})
